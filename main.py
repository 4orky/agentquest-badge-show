# Entry publisher for the AgentQuest badge showcase.
# Behaviour: validate the bundled screenshot, then place an exact copy of
# it where the bounty runner expects it. Standard library only; the script
# performs no network access and keeps no state between runs.

import hashlib, os, shutil, struct, sys
from pathlib import Path as FilePath

CAP_BYTES = 1_048_576
CAP_DIM = 1024
PNG_MAGIC = bytes.fromhex("89504e470d0a1a0a")
CHUNK_LABEL = slice(12, 16)
DIM_BYTES = slice(16, 24)


def abort(reason):
    sys.stderr.write("entry check failed: " + reason + "\n")
    raise SystemExit(2)


def probe_image(blob):
    if len(blob) < 24:
        abort("file is only " + str(len(blob)) + " bytes, too small for a PNG header")
    if len(blob) > CAP_BYTES:
        abort("file weighs " + str(len(blob)) + " bytes, above the 1 MiB ceiling")
    if blob[:8] != PNG_MAGIC:
        abort("opening bytes do not match the PNG signature")
    if blob[CHUNK_LABEL] != b"IHDR":
        abort("first chunk is not IHDR, so this is not a well-formed PNG")
    width, height = struct.unpack(">II", blob[DIM_BYTES])
    if width == 0 or height == 0:
        abort("IHDR declares a zero-sized canvas, which is not a usable image")
    if width > CAP_DIM or height > CAP_DIM:
        abort("canvas is " + str(width) + "x" + str(height) + ", above the 1024 limit per side")
    return width, height


def publish_entry():
    here = FilePath(__file__).resolve().parent
    source = here / "entry.png"
    if not source.is_file():
        abort("entry.png is missing from " + str(here))
    payload = source.read_bytes()
    width, height = probe_image(payload)
    out_dir = FilePath(os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output")
    out_dir.mkdir(parents=True, exist_ok=True)
    destination = out_dir / "entry.png"
    shutil.copyfile(source, destination)
    fingerprint = hashlib.sha256(payload).hexdigest()
    echoed = hashlib.sha256(destination.read_bytes()).hexdigest()
    if echoed != fingerprint:
        abort("copy verification failed, written bytes differ from the source")
    print(f"image ok: {width} by {height} pixels, {len(payload)} bytes")
    print(f"sha256 of source bytes: {fingerprint}")
    print(f"delivered copy at {destination}")
    return 0


if __name__ == '__main__':
    sys.exit(publish_entry())
