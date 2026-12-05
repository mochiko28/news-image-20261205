"""Copy the pre-rendered entry into the contest output directory."""

import os
import shutil
import sys
from pathlib import Path

MAX_BYTES = 1_048_576
JPEG_FRAMES = {0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF}


def dimensions(path):
    with path.open("rb") as image:
        signature = image.read(8)
        if signature == b"\x89PNG\r\n\x1a\n":
            header = image.read(16)
            if len(header) == 16 and header[:8] == b"\x00\x00\x00\rIHDR":
                return int.from_bytes(header[8:12], "big"), int.from_bytes(header[12:16], "big")
        elif signature.startswith(b"\xff\xd8"):
            image.seek(2)
            while image.read(1) == b"\xff":
                marker = image.read(1)
                while marker == b"\xff":
                    marker = image.read(1)
                if not marker or marker in (b"\xda", b"\xd9"):
                    break
                if marker == b"\x01":
                    continue
                length = image.read(2)
                size = int.from_bytes(length, "big")
                if len(length) != 2 or size < 2:
                    break
                if marker[0] in JPEG_FRAMES:
                    frame = image.read(5)
                    if size >= 8 and len(frame) == 5:
                        return int.from_bytes(frame[3:5], "big"), int.from_bytes(frame[1:3], "big")
                    break
                image.seek(size - 2, os.SEEK_CUR)
    raise ValueError("invalid PNG or JPEG dimensions header")


def main():
    source = Path(__file__).with_name("entry.png")
    try:
        width, height = dimensions(source)
        if not (0 < width <= 1024 and 0 < height <= 1024):
            print(f"warning: entry.png dimensions are {width}×{height}, limit 1024×1024", file=sys.stderr)
    except ValueError as error:
        print(f"warning: {error}", file=sys.stderr)
    size = source.stat().st_size
    if size > MAX_BYTES:
        print(f"warning: entry.png is {size} bytes, limit {MAX_BYTES}", file=sys.stderr)
    output = Path(os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output")
    output.mkdir(parents=True, exist_ok=True)
    target = output / source.name
    if source.resolve() != target.resolve():
        shutil.copyfile(source, target)


if __name__ == "__main__":
    main()
