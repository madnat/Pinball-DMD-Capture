"""Upload the D1 clone build to an explicitly selected USB serial port."""

import argparse
from pathlib import Path
import subprocess
import sys

from serial.tools import list_ports


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", required=True)
    parser.add_argument("--confirm-upload", required=True, action="store_true")
    args = parser.parse_args()

    port = next((item for item in list_ports.comports() if item.device == args.port), None)
    if port is None or port.vid is None or port.pid is None:
        parser.error("Select an enumerated USB serial port for the D1 clone.")
    if (port.vid, port.pid, port.serial_number) == (0x10C4, 0xEA60, "02073BE4"):
        parser.error("This port belongs to the existing TTGO adapter. Select the D1 clone.")

    print(f"Uploading via {port.device} ({port.vid:04x}:{port.pid:04x}, {port.serial_number})", flush=True)
    return subprocess.call([
        str(Path.home() / ".platformio" / "penv" / "bin" / "pio"), "run",
        "-d", str(Path(__file__).resolve().parent), "-e", "d1_clone",
        "-t", "upload", "--upload-port", port.device,
    ])


if __name__ == "__main__":
    sys.exit(main())
