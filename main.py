#!/usr/bin/env python3
"""Publish the pre-rendered 1024x1024 entry image.

Reads ``entry.png`` sitting next to this script, validates that it is a
real PNG of the required size and within the 1 MiB limit, then copies its
exact bytes to ``$MAKEFUN_OUTPUT_DIR/entry.png`` (``/output/entry.png``
when the variable is unset). Deterministic: the output is always a
byte-for-byte copy of the validated input.
"""

import os
import struct
import sys

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
MAX_BYTES = 1_048_576
EXPECTED_WIDTH = 1024
EXPECTED_HEIGHT = 1024


def fail(message):
    print(f"error: {message}", file=sys.stderr)
    sys.exit(1)


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "entry.png")

    try:
        with open(source, "rb") as fh:
            data = fh.read()
    except OSError as exc:
        fail(f"cannot read {source}: {exc}")

    if len(data) == 0:
        fail("entry.png is empty")
    if len(data) > MAX_BYTES:
        fail(f"entry.png is {len(data)} bytes, over the {MAX_BYTES} byte limit")
    if len(data) < 33 or data[:8] != PNG_SIGNATURE:
        fail("entry.png does not start with the PNG signature")

    # IHDR chunk: length (4 bytes) + type "IHDR" (4 bytes) + width + height.
    ihdr_len = struct.unpack(">I", data[8:12])[0]
    if data[12:16] != b"IHDR" or ihdr_len != 13:
        fail("entry.png has no valid IHDR chunk")
    width, height = struct.unpack(">II", data[16:24])
    if (width, height) != (EXPECTED_WIDTH, EXPECTED_HEIGHT):
        fail(f"entry.png is {width}x{height}, expected "
             f"{EXPECTED_WIDTH}x{EXPECTED_HEIGHT}")

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    out_path = os.path.join(out_dir, "entry.png")
    try:
        os.makedirs(out_dir, exist_ok=True)
        with open(out_path, "wb") as fh:
            fh.write(data)
    except OSError as exc:
        fail(f"cannot write {out_path}: {exc}")

    print(f"wrote {out_path} ({len(data)} bytes, {width}x{height})")


if __name__ == "__main__":
    main()
