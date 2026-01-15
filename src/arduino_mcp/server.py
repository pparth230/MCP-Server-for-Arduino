"""Arduino MCP Server - Main entry point."""

import asyncio
import json
from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent

from .tools.board import list_boards, get_board_info
from .tools.upload import upload_sketch
from .tools.serial import serial_monitor, serial_send, stop_monitor

# Initialize the MCP server
server = Server("arduino-mcp-server")


@server.list_tools()
async def list_tools() -> list[Tool]:
    """List all available Arduino tools."""
    return [
        Tool(
            name="list_boards",
            description="List all connected Arduino boards with their ports and board types",
            inputSchema={
                "type": "object",
                "properties": {},
                "required": [],
            },
        ),
        Tool(
            name="get_board_info",
            description="Get detailed information about a specific board including available pins and capabilities",
            inputSchema={
                "type": "object",
                "properties": {
                    "fqbn": {
                        "type": "string",
                        "description": "Fully Qualified Board Name (e.g., arduino:avr:uno)",
                    },
                },
                "required": ["fqbn"],
            },
        ),
        Tool(
            name="upload_sketch",
            description="Compile and upload an Arduino sketch to a connected board",
            inputSchema={
                "type": "object",
                "properties": {
                    "sketch_path": {
                        "type": "string",
                        "description": "Path to the .ino sketch file or sketch directory",
                    },
                    "port": {
                        "type": "string",
                        "description": "Serial port (e.g., /dev/ttyUSB0, COM3)",
                    },
                    "fqbn": {
                        "type": "string",
                        "description": "Fully Qualified Board Name (e.g., arduino:avr:uno)",
                    },
                },
                "required": ["sketch_path", "port", "fqbn"],
            },
        ),
        Tool(
            name="serial_monitor",
            description="Read data from the serial port of a connected Arduino",
            inputSchema={
                "type": "object",
                "properties": {
                    "port": {
                        "type": "string",
                        "description": "Serial port (e.g., /dev/ttyUSB0, COM3)",
                    },
                    "baud_rate": {
                        "type": "integer",
                        "description": "Baud rate for serial communication (default: 9600)",
                        "default": 9600,
                    },
                    "duration": {
                        "type": "integer",
                        "description": "How long to monitor in seconds (default: 5)",
                        "default": 5,
                    },
                },
                "required": ["port"],
            },
        ),
        Tool(
            name="serial_send",
            description="Send data/commands to Arduino via serial port",
            inputSchema={
                "type": "object",
                "properties": {
                    "port": {
                        "type": "string",
                        "description": "Serial port (e.g., /dev/ttyUSB0, COM3)",
                    },
                    "message": {
                        "type": "string",
                        "description": "Message to send to the Arduino",
                    },
                    "baud_rate": {
                        "type": "integer",
                        "description": "Baud rate for serial communication (default: 9600)",
                        "default": 9600,
                    },
                },
                "required": ["port", "message"],
            },
        ),
    ]


@server.call_tool()
async def call_tool(name: str, arguments: dict) -> list[TextContent]:
    """Handle tool calls."""
    try:
        if name == "list_boards":
            result = await list_boards()
        elif name == "get_board_info":
            result = await get_board_info(arguments["fqbn"])
        elif name == "upload_sketch":
            result = await upload_sketch(
                sketch_path=arguments["sketch_path"],
                port=arguments["port"],
                fqbn=arguments["fqbn"],
            )
        elif name == "serial_monitor":
            result = await serial_monitor(
                port=arguments["port"],
                baud_rate=arguments.get("baud_rate", 9600),
                duration=arguments.get("duration", 5),
            )
        elif name == "serial_send":
            result = await serial_send(
                port=arguments["port"],
                message=arguments["message"],
                baud_rate=arguments.get("baud_rate", 9600),
            )
        else:
            result = {"error": f"Unknown tool: {name}"}

        return [TextContent(type="text", text=json.dumps(result, indent=2))]

    except Exception as e:
        return [TextContent(type="text", text=json.dumps({"error": str(e)}, indent=2))]


def main():
    """Run the Arduino MCP server."""
    async def run():
        async with stdio_server() as (read_stream, write_stream):
            await server.run(read_stream, write_stream, server.create_initialization_options())

    asyncio.run(run())


if __name__ == "__main__":
    main()
