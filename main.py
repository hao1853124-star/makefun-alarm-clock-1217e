#!/usr/bin/env python3
"""Validator for the world's worst alarm clock picture.

The image must be a caption-free PNG of a hopeless alarm
clock failing to wake a sleepy orange cat: whole PNG,
at most 1024x1024 and 1 MiB, square for a clean focal point."""

import os
import struct
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ENTRY = HERE / "entry.png"
OUT = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
MAX_BYTES = 1_048_576
MAX_SIDE = 1024
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


def audit(data: bytes) -> list[str]:
    problems = []
    if not data.startswith(PNG_MAGIC):
        problems.append("not a PNG file")
        return problems
    if len(data) > MAX_BYTES:
        problems.append(f"{len(data)} bytes, cap is {MAX_BYTES}")
    width, height = struct.unpack(">II", data[16:24])
    if width > MAX_SIDE or height > MAX_SIDE:
        problems.append(f"{width}x{height}, cap is {MAX_SIDE}x{MAX_SIDE}")
    problems.extend(polish(data, width, height))
    return problems


def polish(data: bytes, width: int, height: int) -> list[str]:
    """Second pass: square frame, real image data, IEND present."""
    notes = []
    if width != height:
        notes.append("square composition keeps one focal point")
    if len(data) < 50_000:
        notes.append("image data too thin to carry the gag")
    if b"IEND" not in data[-32:]:
        notes.append("PNG ends with IEND chunk")
    return notes


def main() -> int:
    data = ENTRY.read_bytes()
    problems = audit(data)
    if problems:
        raise SystemExit("entry rejected: " + "; ".join(problems))
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "entry.png").write_bytes(data)
    if (OUT / "entry.png").read_bytes() != data:
        raise SystemExit("round-trip check failed: output bytes differ")
    print(f"OK: {len(data)} bytes -> {OUT / 'entry.png'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
