"""Sketch compilation and upload tools."""

import asyncio
import os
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


async def compile_sketch(sketch_path: str, fqbn: str) -> dict[str, Any]:
    """Compile an Arduino sketch without uploading."""
    # Validate sketch path
    if not os.path.exists(sketch_path):
        return {"error": f"Sketch not found: {sketch_path}"}

    # If it's a file, use the directory
    if os.path.isfile(sketch_path):
        sketch_dir = os.path.dirname(sketch_path)
        if not sketch_dir:
            sketch_dir = "."
    else:
        sketch_dir = sketch_path

    try:
        stdout, stderr, code = await run_arduino_cli(
            "compile",
            "--fqbn", fqbn,
            sketch_dir,
        )

        if code != 0:
            return {
                "success": False,
                "error": "Compilation failed",
                "details": stderr or stdout,
            }

        return {
            "success": True,
            "message": "Compilation successful",
            "output": stdout,
        }

    except Exception as e:
        return {"error": str(e)}


async def upload_sketch(sketch_path: str, port: str, fqbn: str) -> dict[str, Any]:
    """Compile and upload an Arduino sketch to a board."""
    # Validate sketch path
    if not os.path.exists(sketch_path):
        return {"error": f"Sketch not found: {sketch_path}"}

    # If it's a file, use the directory
    if os.path.isfile(sketch_path):
        sketch_dir = os.path.dirname(sketch_path)
        if not sketch_dir:
            sketch_dir = os.path.dirname(os.path.abspath(sketch_path))
    else:
        sketch_dir = sketch_path

    try:
        # First compile
        stdout, stderr, code = await run_arduino_cli(
            "compile",
            "--fqbn", fqbn,
            sketch_dir,
        )

        if code != 0:
            return {
                "success": False,
                "stage": "compilation",
                "error": "Compilation failed",
                "details": stderr or stdout,
            }

        # Then upload
        stdout, stderr, code = await run_arduino_cli(
            "upload",
            "--fqbn", fqbn,
            "--port", port,
            sketch_dir,
        )

        if code != 0:
            return {
                "success": False,
                "stage": "upload",
                "error": "Upload failed",
                "details": stderr or stdout,
            }

        return {
            "success": True,
            "message": f"Successfully compiled and uploaded to {port}",
            "sketch": sketch_dir,
            "board": fqbn,
            "port": port,
        }

    except Exception as e:
        return {"error": str(e)}
