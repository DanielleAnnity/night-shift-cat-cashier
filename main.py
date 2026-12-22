"""One Image: a cat working the night shift at a convenience store.

The picture: Mo, a tuxedo cat in the store's teal vest and name tag, half-asleep at
3 a.m., scans a wedge of cheese for a tiny mouse customer, coffee beside the till.

Copies the stored picture, unchanged, to /output/entry.png (JPEG bytes are accepted
under that name). OUTPUT_DIR replaces /output for a local run.
"""

import hashlib
import os
from pathlib import Path

PICTURE = Path(__file__).resolve().parent / "night-shift-cat.jpg"
EXPECTED_SHA256 = "867c53ca02b2ecd66d332ce4469dddf5f838b1e4283232052b71417eb49eabdd"
EXPECTED_BYTES = 522_585
MAX_BYTES = 1_048_576


def load_picture() -> bytes:
    data = PICTURE.read_bytes()
    if len(data) != EXPECTED_BYTES:
        raise SystemExit(f"night-shift-cat.jpg is {len(data)} bytes, expected {EXPECTED_BYTES}")
    if hashlib.sha256(data).hexdigest() != EXPECTED_SHA256:
        raise SystemExit("night-shift-cat.jpg changed: its sha256 no longer matches")
    return data


def jpeg_size(data: bytes) -> tuple:
    """Width and height from the first start-of-frame marker (no Pillow on the grader)."""
    if data[:2] != b"\xff\xd8":
        raise SystemExit("not a JPEG")
    pos = 2
    while pos + 9 < len(data):
        if data[pos] != 0xFF:
            pos += 1
            continue
        marker, length = data[pos + 1], int.from_bytes(data[pos + 2:pos + 4], "big")
        if marker in (0xC0, 0xC1, 0xC2):
            height = int.from_bytes(data[pos + 5:pos + 7], "big")
            width = int.from_bytes(data[pos + 7:pos + 9], "big")
            return width, height
        pos += 2 + length
    raise SystemExit("no frame header found")


if __name__ == "__main__":
    picture = load_picture()
    if jpeg_size(picture) != (1024, 1024) or len(picture) > MAX_BYTES:
        raise SystemExit("the gate wants 1024x1024 and at most 1 MiB")
    out_dir = Path(os.environ.get("OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "entry.png").write_bytes(picture)
