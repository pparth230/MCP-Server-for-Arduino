"""Board detection and information tools using arduino-cli."""

import asyncio
import json
import shutil
from typing import Any


async def run_arduino_cli(*args: str) -> tuple[str, str, int]:
    """Run arduino-cli command and return stdout, stderr, return code."""
    cli_path = shutil.which("arduino-cli")
    if not cli_path:
        raise RuntimeError(
            "arduino-cli not found. Please install it: "
            "https://arduino.github.io/arduino-cli/installation/"
        )

    process = await asyncio.create_subprocess_exec(
        cli_path,
        *args,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE,
    )
    stdout, stderr = await process.communicate()
    return stdout.decode(), stderr.decode(), process.returncode


async def list_boards() -> dict[str, Any]:
    """List all connected Arduino boards."""
    try:
        stdout, stderr, code = await run_arduino_cli("board", "list", "--format", "json")

        if code != 0:
            return {"error": f"arduino-cli failed: {stderr}"}

        boards_data = json.loads(stdout) if stdout.strip() else []

        # Parse and format the board information
        boards = []
        for item in boards_data:
            port = item.get("port", {})
            matching_boards = item.get("matching_boards", [])

            board_info = {
                "port": port.get("address", "unknown"),
                "protocol": port.get("protocol", "unknown"),
                "type": port.get("protocol_label", "unknown"),
            }

            if matching_boards:
                board_info["board_name"] = matching_boards[0].get("name", "unknown")
                board_info["fqbn"] = matching_boards[0].get("fqbn", "unknown")
            else:
                board_info["board_name"] = "Unknown (not identified)"
                board_info["fqbn"] = None

            boards.append(board_info)

        return {
            "boards": boards,
            "count": len(boards),
            "message": f"Found {len(boards)} connected board(s)" if boards else "No boards detected",
        }

    except json.JSONDecodeError as e:
        return {"error": f"Failed to parse arduino-cli output: {e}"}
    except Exception as e:
        return {"error": str(e)}


async def get_board_info(fqbn: str) -> dict[str, Any]:
    """Get detailed information about a specific board type."""
    try:
        stdout, stderr, code = await run_arduino_cli("board", "details", "--fqbn", fqbn, "--format", "json")

        if code != 0:
            return {"error": f"arduino-cli failed: {stderr}"}

        if not stdout.strip():
            return {"error": f"No information found for board: {fqbn}"}

        board_data = json.loads(stdout)

        # Extract useful information
        info = {
            "fqbn": fqbn,
            "name": board_data.get("name", "Unknown"),
            "version": board_data.get("version", "Unknown"),
            "properties_id": board_data.get("properties_id", "Unknown"),
            "official": board_data.get("official", False),
        }

        # Extract programmer information if available
        programmers = board_data.get("programmers", [])
        if programmers:
            info["programmers"] = [
                {"id": p.get("id"), "name": p.get("name")}
                for p in programmers
            ]

        # Extract config options if available
        config_options = board_data.get("config_options", [])
        if config_options:
            info["config_options"] = [
                {
                    "option": opt.get("option"),
                    "option_label": opt.get("option_label"),
                    "values": [
                        {"value": v.get("value"), "label": v.get("value_label")}
                        for v in opt.get("values", [])
                    ],
                }
                for opt in config_options
            ]

        return info

    except json.JSONDecodeError as e:
        return {"error": f"Failed to parse arduino-cli output: {e}"}
    except Exception as e:
        return {"error": str(e)}
