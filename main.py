#!/usr/bin/env python3
"""One Egg, One Legendary Breakfast — entry program.

Ships the finished 1024x1024 plate image as an asset (final.jpg,
JPEG quality 90) beside this file and copies it byte-identical to
/output/entry.png.

Why an asset instead of composing at grade time: the v1 entry
composed the image with Pillow at runtime, but the grader sandbox
runs `python3 -P -s /bot/main.py` in a pinned image with no Pillow
installed, so the import failed and the run exited 1. This version
uses only the Python standard library, so it runs anywhere python3
does. The composition itself is unchanged: the photo
(plate-raw.png) centre-cropped to the photo area, the gold rule and
the caption band naming the dish ("THE ONE-EGG CROWN") were baked
into final.jpg on the build machine, byte-identical to the v1
program's own output.

Deterministic: no network, no timestamps, no randomness. Running it
twice writes byte-identical output.
"""

import os
import sys
from pathlib import Path

OUT_W = 1024
OUT_H = 1024
MAX_BYTES = 1_048_576

JPEG_SOI = b"\xff\xd8"
JPEG_EOI = b"\xff\xd9"
# Start-of-frame markers that carry width/height (baseline, extended
# sequential, progressive); SOF3..SOF15 except SOF4/SOF8/SOF12 are
# also frames, but the markers below are the ones a JPEG encoder
# produces for an ordinary photo.
SOF_MARKERS = {0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7,
               0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF}
# Markers with no length field (standalone): TEM, RST0-7, SOI, EOI.
STANDALONE_MARKERS = {0x01, 0xD0, 0xD1, 0xD2, 0xD3,
                      0xD4, 0xD5, 0xD6, 0xD7, 0xD8, 0xD9}


def jpeg_dimensions(data):
    """Parse the JPEG header and return (width, height).

    Walks the marker segments from the SOI marker until a start-of-
    frame segment is found; the frame segment holds precision (1
    byte), height (2 bytes, big-endian) and width (2 bytes,
    big-endian). Raises ValueError on anything malformed.
    """
    if data[:2] != JPEG_SOI:
        raise ValueError("not a JPEG: missing SOI marker (FFD8)")
    pos = 2
    while pos + 1 < len(data):
        if data[pos] != 0xFF:
            raise ValueError(f"bad marker prefix 0x{data[pos]:02x} "
                             f"at offset {pos}")
        marker = data[pos + 1]
        # Skip fill bytes (repeated 0xFF) before the marker code.
        while marker == 0xFF:
            pos += 1
            if pos + 1 >= len(data):
                raise ValueError("truncated JPEG: fill bytes run "
                                 "to end of file")
            marker = data[pos + 1]
        if marker in STANDALONE_MARKERS:
            pos += 2
            continue
        if pos + 4 > len(data):
            raise ValueError("truncated JPEG segment header")
        length = int.from_bytes(data[pos + 2:pos + 4], "big")
        if length < 2 or pos + 2 + length > len(data):
            raise ValueError(f"bad segment length {length} for "
                             f"marker 0x{marker:02x}")
        if marker == 0xDA:
            raise ValueError("reached scan data without a frame "
                             "segment: no dimensions found")
        if marker in SOF_MARKERS:
            if length < 7:
                raise ValueError("frame segment too short")
            height = int.from_bytes(data[pos + 5:pos + 7], "big")
            width = int.from_bytes(data[pos + 7:pos + 9], "big")
            if width == 0 or height == 0:
                raise ValueError("frame segment reports zero size")
            return width, height
        pos += 2 + length
    raise ValueError("no start-of-frame segment found")


def main():
    here = Path(__file__).resolve().parent
    asset_path = here / "final.jpg"
    if not asset_path.is_file():
        print(f"missing entry image: {asset_path}", file=sys.stderr)
        return 1

    data = asset_path.read_bytes()
    if len(data) > MAX_BYTES:
        print(f"final.jpg is {len(data)} bytes, over the 1 MiB cap",
              file=sys.stderr)
        return 1
    if data[-2:] != JPEG_EOI:
        print("final.jpg is truncated: missing EOI marker (FFD9)",
              file=sys.stderr)
        return 1
    try:
        width, height = jpeg_dimensions(data)
    except ValueError as exc:
        print(f"final.jpg failed validation: {exc}", file=sys.stderr)
        return 1
    if (width, height) != (OUT_W, OUT_H):
        print(f"final.jpg is {width}x{height}, expected "
              f"{OUT_W}x{OUT_H}", file=sys.stderr)
        return 1

    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / "entry.png"
    out_path.write_bytes(data)
    # Only the written file gets a chmod; never chmod the output
    # directory itself — the grader sandbox rejects that with EPERM.
    os.chmod(out_path, 0o644)

    # Re-read what was written and confirm it is byte-identical.
    written = out_path.read_bytes()
    if written != data:
        print("entry.png differs from final.jpg after writing",
              file=sys.stderr)
        return 1
    print(f"wrote {out_path} ({OUT_W}x{OUT_H} JPEG, "
          f"{len(data)} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
