"""Arduino MCP tools for hardware interaction."""

from .board import list_boards, get_board_info
from .upload import upload_sketch
from .serial import serial_monitor, serial_send

__all__ = [
    "list_boards",
    "get_board_info",
    "upload_sketch",
    "serial_monitor",
    "serial_send",
]
