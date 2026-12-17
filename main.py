#!/usr/bin/env python3
"""Ship the worst-alarm-clock picture.

Reads the caption-free PNG kept beside this script, checks
it is a whole square image inside the size caps, then
copies it to the output folder untouched.
"""

import os
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PICTURE = ROOT / "entry.png"
DEST = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
BYTE_LIMIT = 1_048_576
SIDE_LIMIT = 1024
SIGNATURE = bytes((137, 80, 78, 71, 13, 10, 26, 10))


def check(data):
    """Collect every way the picture could miss the gate."""
    faults = []
    if not data.startswith(SIGNATURE):
        return ["picture is not a PNG"]
    if len(data) > BYTE_LIMIT:
        faults.append(f"picture is {len(data)} bytes, limit {BYTE_LIMIT}")
    width, height = struct.unpack(">II", data[16:24])
    if max(width, height) > SIDE_LIMIT:
        faults.append(f"picture is {width}x{height}, side limit {SIDE_LIMIT}")
    faults.extend(second_look(data, width, height))
    return faults


def second_look(data, width, height):
    """Polish pass: square frame, substance, clean ending."""
    faults = []
    if width != height:
        faults.append("square frame keeps one focal point")
    if len(data) < 50_000:
        faults.append("too little image to carry the gag")
    if b"IEND" not in data[-32:]:
        faults.append("PNG should end with its IEND chunk")
    if width < 512:
        faults.append("picture too small to read the gag")
    return faults


def run():
    data = PICTURE.read_bytes()
    faults = check(data)
    if faults:
        raise SystemExit("picture refused: " + "; ".join(faults))
    DEST.mkdir(parents=True, exist_ok=True)
    target = DEST / "entry.png"
    target.write_bytes(data)
    if target.read_bytes() != data:
        raise SystemExit("copy differs from the picture on disk")
    print(f"alarm ready: {len(data)} bytes at {target}")
    return 0


if __name__ == "__main__":
    sys.exit(run())
