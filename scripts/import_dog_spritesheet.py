#!/usr/bin/env python3
"""Slice a 9x7 chroma-keyed dog sheet into the watch-face sprite files."""

import argparse
import math
import subprocess
import tempfile
from pathlib import Path

from polaroid_helper import load_bmp, save_png

SHEET_COLUMNS = 9
SHEET_ROWS = 7
FRAME_WIDTH = 156
FRAME_HEIGHT = 192
KEY_COLOR = (0, 255, 0)
KEY_DISTANCE = 48


def sprite_names():
    names = []
    for prefix, count in (
        ("pip_idle", 4),
        ("pip_poke", 4),
        ("pip_eat", 10),
        ("pip_fetch", 6),
        ("pip_belly", 4),
        ("pip_trick", 4),
        ("pip_playdead", 4),
        ("pip_celebrate", 4),
        ("pip_stretch", 3),
        ("pip_droopy", 2),
        ("pip_charge", 3),
        ("pip_excited", 3),
    ):
        names.extend(f"{prefix}_{index}.png" for index in range(count))

    names.extend(("pip_micro_tilt.png",))
    names.extend(f"pip_micro_scratch_{index}.png" for index in range(2))
    names.extend(f"pip_micro_sneeze_{index}.png" for index in range(3))
    names.extend(("pip_micro_hop.png", "pip_look_left.png", "pip_look_right.png"))
    names.extend(f"pip_sleep_{index}.png" for index in range(2))
    names.append("pip_aod.png")
    return names


def convert_to_bmp(source: Path, destination: Path):
    subprocess.run(
        ["sips", "-s", "format", "bmp", str(source), "--out", str(destination)],
        check=True,
        stdout=subprocess.DEVNULL,
    )


def near_key_color(color):
    return math.dist(color, KEY_COLOR) <= KEY_DISTANCE


def resize_cell(buf, source_width, source_height, is_aod):
    frame = bytearray(FRAME_WIDTH * FRAME_HEIGHT * 4)
    for y in range(FRAME_HEIGHT):
        source_y = min(source_height - 1, y * source_height // FRAME_HEIGHT)
        for x in range(FRAME_WIDTH):
            source_x = min(source_width - 1, x * source_width // FRAME_WIDTH)
            offset = (source_y * source_width + source_x) * 4
            red, green, blue, alpha = buf[offset:offset + 4]
            color = (red, green, blue)
            if alpha == 0:
                continue
            if is_aod:
                distance = math.dist(color, KEY_COLOR)
                if distance <= 110:
                    continue
                color = (142, 150, 164)
            elif (
                near_key_color(color)
                or (green > 40 and green > max(red, blue) * 1.15)
            ):
                continue
            target_offset = (y * FRAME_WIDTH + x) * 4
            frame[target_offset:target_offset + 4] = bytes((*color, alpha))
    return frame


def import_sheet(source: Path, output_dir: Path):
    names = sprite_names()
    if len(names) != SHEET_COLUMNS * SHEET_ROWS:
        raise RuntimeError(f"Expected 63 sprite names, found {len(names)}")
    if not source.is_file():
        raise FileNotFoundError(f"Sprite sheet not found: {source}")

    with tempfile.TemporaryDirectory(prefix="pip-sprites-") as temp_dir:
        bmp_path = Path(temp_dir) / "sheet.bmp"
        convert_to_bmp(source, bmp_path)
        buf, width, height = load_bmp(str(bmp_path))

    expected_ratio = (SHEET_COLUMNS * FRAME_WIDTH) / (SHEET_ROWS * FRAME_HEIGHT)
    actual_ratio = width / height
    if abs(actual_ratio - expected_ratio) > 0.02:
        raise ValueError(
            f"Expected a 9x7 sheet with aspect ratio near {expected_ratio:.4f}; "
            f"received {width}x{height} ({actual_ratio:.4f})"
        )

    output_dir.mkdir(parents=True, exist_ok=True)
    for index, name in enumerate(names):
        row, column = divmod(index, SHEET_COLUMNS)
        x0 = round(column * width / SHEET_COLUMNS)
        x1 = round((column + 1) * width / SHEET_COLUMNS)
        y0 = round(row * height / SHEET_ROWS)
        y1 = round((row + 1) * height / SHEET_ROWS)
        cell_width = x1 - x0
        cell_height = y1 - y0
        cell = bytearray(cell_width * cell_height * 4)
        for y in range(cell_height):
            source_start = ((y0 + y) * width + x0) * 4
            target_start = y * cell_width * 4
            cell[target_start:target_start + cell_width * 4] = buf[
                source_start:source_start + cell_width * 4
            ]
        frame = resize_cell(cell, cell_width, cell_height, name == "pip_aod.png")
        save_png(frame, FRAME_WIDTH, FRAME_HEIGHT, str(output_dir / name))

    print(f"Imported {len(names)} frames into {output_dir}")


def main():
    root = Path(__file__).resolve().parent.parent
    target_dir = root / "assets" / "466x466-amazfit-active-2-round" / "sprites"
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sheet", type=Path, help="9x7 PNG sprite sheet")
    parser.add_argument("--output-dir", type=Path, default=target_dir)
    args = parser.parse_args()
    import_sheet(args.sheet.expanduser(), args.output_dir.expanduser())


if __name__ == "__main__":
    main()
