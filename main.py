#!/usr/bin/env python3
"""agentquest-badge-show: copy the entry image to /output/entry.png.

The entry is a real screenshot of the entrant's AgentQuest profile on BNB
Chain (wallet 0xd010bDF93F9FD684C11F53DCedC95eA079624dC3), taken after the
wallet's first daily check-in on 3 December 2026, framed with the
first-check-in line written into the picture. The screenshot itself is
bundled in this repository as entry.png; running this script only copies
those exact bytes, so repeated runs always produce identical output. It
uses only the Python standard library and never touches the network.
"""
import hashlib
import os
import sys
from pathlib import Path

SOURCE = Path(__file__).resolve().parent / "entry.png"
TARGET = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")) / "entry.png"
MAX_BYTES = 1024 * 1024
MAX_SIDE = 1024


def digest(path):
    h = hashlib.sha256()
    with open(path, "rb") as handle:
        while True:
            block = handle.read(1024 * 1024)
            if not block:
                break
            h.update(block)
    return h.hexdigest()


def check_png(data):
    """Fail unless data is a PNG within the bounty's size limits."""
    if len(data) > MAX_BYTES:
        print("error: entry.png is %d bytes, over the 1 MiB cap" % len(data),
              file=sys.stderr)
        sys.exit(1)
    if data[:8] != b"\x89PNG\r\n\x1a\n" or data[12:16] != b"IHDR":
        print("error: entry.png is not a PNG", file=sys.stderr)
        sys.exit(1)
    width = int.from_bytes(data[16:20], "big")
    height = int.from_bytes(data[20:24], "big")
    if width > MAX_SIDE or height > MAX_SIDE:
        print("error: entry.png is %dx%d, over the 1024x1024 cap"
              % (width, height), file=sys.stderr)
        sys.exit(1)
    print("entry.png: %dx%d, %d bytes, sha256 %s"
          % (width, height, len(data), hashlib.sha256(data).hexdigest()))


def main():
    if not SOURCE.exists():
        print("error: entry.png not found next to main.py", file=sys.stderr)
        sys.exit(1)
    data = SOURCE.read_bytes()
    check_png(data)
    TARGET.parent.mkdir(parents=True, exist_ok=True)
    TARGET.write_bytes(data)
    print("wrote %s (%s)" % (TARGET, digest(TARGET)))


if __name__ == "__main__":
    main()
