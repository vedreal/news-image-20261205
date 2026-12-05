#!/usr/bin/env python3
"""news-image-20261205: deliver the pre-rendered 5 December 2026 news image.

The image itself was rendered once, ahead of time, from the verified
stories of Saturday 5 December 2026 (US jobs shock, the Sarov blast,
the RBI rate rise to 6%, and King Charles's 10 AI principles) and is
held in this repository as entry.png. This program does no drawing:
it only copies that file to the grader's output directory.

Standard library only, so it runs in the grader's bare container:
os, shutil, struct and sys. No network, no randomness, no clock,
no third-party imports. The copy is deterministic, both runs write
the same bytes. Before copying, the program validates the file:
PNG magic bytes, whole-file IEND trailer, at most 1 MiB, and each
side at most 1024 pixels, then checks the written copy byte for byte.
"""

import hashlib
import os
import shutil
import struct
import sys

PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
MAX_BYTES = 1048576
MAX_SIDE = 1024
SOURCE_NAME = "entry.png"


def die(message):
    print("news-image-20261205: error: " + message, file=sys.stderr)
    sys.exit(1)


def image_size(data):
    """Return (width, height) from the PNG IHDR chunk, or None."""
    if len(data) < 33:
        return None
    if data[12:16] != b"IHDR":
        return None
    width, height = struct.unpack(">II", data[16:24])
    return width, height


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, SOURCE_NAME)

    if not os.path.isfile(source):
        die("missing " + SOURCE_NAME + " next to main.py")

    try:
        with open(source, "rb") as handle:
            data = handle.read()
    except OSError as exc:
        die("cannot read " + SOURCE_NAME + ": " + str(exc))

    if data[:8] != PNG_MAGIC:
        die(SOURCE_NAME + " is not a PNG (bad magic bytes)")
    if len(data) > MAX_BYTES:
        die(SOURCE_NAME + " is over 1 MiB: %d bytes" % len(data))
    if b"IEND" not in data[-12:]:
        die(SOURCE_NAME + " is not a whole PNG (no IEND trailer)")

    size = image_size(data)
    if size is None:
        die(SOURCE_NAME + " has no readable IHDR chunk")
    width, height = size
    if width > MAX_SIDE or height > MAX_SIDE:
        die("image is %dx%d, over the 1024x1024 limit" % (width, height))

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    try:
        os.makedirs(out_dir, exist_ok=True)
    except OSError as exc:
        die("cannot create output dir " + out_dir + ": " + str(exc))

    destination = os.path.join(out_dir, "entry.png")
    try:
        shutil.copyfile(source, destination)
    except OSError as exc:
        die("cannot write " + destination + ": " + str(exc))

    with open(destination, "rb") as handle:
        written = handle.read()
    if hashlib.sha256(written).hexdigest() != hashlib.sha256(data).hexdigest():
        die("copied file does not match " + SOURCE_NAME)

    print("wrote %s (%d bytes, %dx%d, sha256 %s)"
          % (destination, len(written), width, height,
             hashlib.sha256(written).hexdigest()))


if __name__ == "__main__":
    main()
