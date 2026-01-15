"""Serial communication tools for Arduino."""

import asyncio
from typing import Any

import serial
import serial.tools.list_ports


def list_serial_ports() -> list[dict[str, str]]:
    """List available serial ports."""
    ports = []
    for port in serial.tools.list_ports.comports():
        ports.append({
            "device": port.device,
            "description": port.description,
            "hwid": port.hwid,
        })
    return ports


async def serial_monitor(
    port: str,
    baud_rate: int = 9600,
    duration: int = 5,
) -> dict[str, Any]:
    """
    Monitor serial output from Arduino for a specified duration.

    Args:
        port: Serial port (e.g., /dev/ttyUSB0, COM3)
        baud_rate: Baud rate for communication (default: 9600)
        duration: How long to monitor in seconds (default: 5)
    """
    try:
        # Run serial reading in a thread to not block
        def read_serial():
            lines = []
            try:
                with serial.Serial(port, baud_rate, timeout=1) as ser:
                    # Give Arduino time to reset after connection
                    import time
                    time.sleep(2)

                    start_time = time.time()
                    while (time.time() - start_time) < duration:
                        if ser.in_waiting:
                            line = ser.readline().decode('utf-8', errors='replace').strip()
                            if line:
                                lines.append(line)
                        else:
                            time.sleep(0.1)
            except serial.SerialException as e:
                return {"error": f"Serial error: {e}"}
            return lines

        loop = asyncio.get_event_loop()
        result = await loop.run_in_executor(None, read_serial)

        if isinstance(result, dict) and "error" in result:
            return result

        return {
            "success": True,
            "port": port,
            "baud_rate": baud_rate,
            "duration": duration,
            "lines_received": len(result),
            "data": result,
        }

    except Exception as e:
        return {"error": str(e)}


async def serial_send(
    port: str,
    message: str,
    baud_rate: int = 9600,
) -> dict[str, Any]:
    """
    Send a message to Arduino via serial port.

    Args:
        port: Serial port (e.g., /dev/ttyUSB0, COM3)
        message: Message to send
        baud_rate: Baud rate for communication (default: 9600)
    """
    try:
        def send_message():
            try:
                with serial.Serial(port, baud_rate, timeout=1) as ser:
                    # Give Arduino time to reset after connection
                    import time
                    time.sleep(2)

                    # Send the message
                    ser.write((message + '\n').encode('utf-8'))
                    ser.flush()

                    # Wait a bit and read any response
                    time.sleep(0.5)
                    response_lines = []
                    while ser.in_waiting:
                        line = ser.readline().decode('utf-8', errors='replace').strip()
                        if line:
                            response_lines.append(line)

                    return response_lines
            except serial.SerialException as e:
                return {"error": f"Serial error: {e}"}

        loop = asyncio.get_event_loop()
        result = await loop.run_in_executor(None, send_message)

        if isinstance(result, dict) and "error" in result:
            return result

        return {
            "success": True,
            "port": port,
            "message_sent": message,
            "response": result if result else "No response received",
        }

    except Exception as e:
        return {"error": str(e)}


async def stop_monitor() -> dict[str, Any]:
    """Stop any active serial monitoring (placeholder for future implementation)."""
    return {"message": "Monitor stop requested"}
