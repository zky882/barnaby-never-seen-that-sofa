#!/usr/bin/env python3
"""Barnaby? Never Seen That Sofa.

Copy the entry image (entry.jpg, next to this script) to
/output/entry.png and self-check it before and after writing:
a whole JPEG, 1024x1024, at most 1 MiB, expected sha256, and
the written file byte-identical to entry.jpg. The image is one frame:
a pleading ginger fold-eared cat, a tuft of stuffing on his nose,
and the shredded navy sofa arm he definitely never touched.
"""
import hashlib
import os
import struct
import sys

EXPECTED_SHA256 = "a7f33b0f6a24188991dc0ce7b5f602b87a1fe08ea02cbeeee999c9ce2c73311a"
EXPECTED_SIZE = (1024, 1024)
MAX_BYTES = 1024 * 1024


def jpeg_size(data):
    """Return (width, height) from the JPEG SOF segment."""
    if data[:2] != b"\xff\xd8" or data[-2:] != b"\xff\xd9":
        raise ValueError("not a whole JPEG (missing SOI/EOI markers)")
    i = 2
    while i < len(data) - 9:
        if data[i] != 0xFF:
            raise ValueError("corrupt JPEG segment")
        marker = data[i + 1]
        length = struct.unpack(">H", data[i + 2:i + 4])[0]
        if marker in (0xC0, 0xC1, 0xC2):
            height, width = struct.unpack(">HH", data[i + 5:i + 9])
            return width, height
        i += 2 + length
    raise ValueError("no JPEG SOF segment found")


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, "entry.jpg"), "rb") as fh:
        data = fh.read()
    if len(data) > MAX_BYTES:
        raise ValueError(f"entry is {len(data)} bytes, over 1 MiB")
    size = jpeg_size(data)
    if size != EXPECTED_SIZE:
        raise ValueError(f"entry is {size}, expected {EXPECTED_SIZE}")
    digest = hashlib.sha256(data).hexdigest()
    if digest != EXPECTED_SHA256:
        raise ValueError(f"sha256 {digest} != expected {EXPECTED_SHA256}")
    os.makedirs("/output", exist_ok=True)
    with open("/output/entry.png", "wb") as fh:
        fh.write(data)
    with open("/output/entry.png", "rb") as fh:
        if fh.read() != data:
            raise ValueError("written file differs from entry.jpg")
    print(f"OK /output/entry.png {size[0]}x{size[1]} {len(data)} bytes sha256={digest}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
