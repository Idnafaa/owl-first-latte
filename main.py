"""A sleepy owl barista discovers the crooked heart it just poured.

The judged picture ships beside this program as ``picture.jpg`` — a
1024x1024 cafe scene: a tiny ruffled owl in a green apron, one eye
half-shut and the other wide, still tilting the milk jug over an
oversized mug whose latte heart droops hilariously to one side. This
program checks the picture against the gate (whole JPEG, 1024x1024,
at most 1 MiB) and writes it to ``/output/entry.png``, where the gate
accepts PNG or JPEG bytes.

Standard library only, no network, deterministic.
"""

import os
import shutil
import struct
from pathlib import Path

GATE_BYTES = 1_048_576
GATE_SIZE = (1024, 1024)


def frame_dimensions(data: bytes) -> tuple[int, int]:
    """Pull (width, height) out of a JPEG start-of-frame segment."""
    if data[:2] != b"\xff\xd8":
        raise ValueError("picture.jpg is not a JPEG")
    offset = 2
    while offset + 4 <= len(data):
        if data[offset] != 0xFF:
            raise ValueError("corrupt JPEG marker stream")
        marker = data[offset + 1]
        segment = struct.unpack(">H", data[offset + 2:offset + 4])[0]
        if marker in (0xC0, 0xC1, 0xC2):
            height, width = struct.unpack(">HH", data[offset + 5:offset + 9])
            return width, height
        offset += 2 + segment
    raise ValueError("no start-of-frame segment found")


def output_folder() -> Path:
    chosen = os.environ.get("MAKEFUN_OUTPUT_DIR") or os.environ.get("OUTPUT_DIR")
    return Path(chosen) if chosen else Path("/output")


def main() -> None:
    source = Path(__file__).resolve().parent / "picture.jpg"
    payload = source.read_bytes()
    if len(payload) > GATE_BYTES:
        raise ValueError(f"picture is {len(payload)} bytes, gate is {GATE_BYTES}")
    dimensions = frame_dimensions(payload)
    if dimensions != GATE_SIZE:
        raise ValueError(
            f"picture is {dimensions[0]}x{dimensions[1]}, gate is 1024x1024")
    folder = output_folder()
    folder.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, folder / "entry.png")
    print(f"wrote entry.png ({dimensions[0]}x{dimensions[1]}, "
          f"{len(payload)} bytes)")


if __name__ == "__main__":
    main()
