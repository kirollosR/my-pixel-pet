#!/usr/bin/env python3
"""Import holiday props and dressed Pip poses from the provided 9x7 sheet."""

import math
import subprocess
import tempfile
from pathlib import Path

from polaroid_helper import load_bmp, save_png

SHEET_COLUMNS = 9
SHEET_ROWS = 7
KEY_COLOR = (0, 255, 0)
KEY_DISTANCE = 132

ASSETS = {
    "holiday_tree_0": (4, 0, 84, 114),
    "holiday_tree_1": (4, 0, 84, 114),
    "holiday_palm_tree": (4, 1, 84, 114),
    "holiday_valentine_gift": (4, 2, 60, 48),
    "holiday_valentine_gift_office": (4, 2, 42, 36),
    "holiday_gift_blue": (4, 3, 48, 36),
    "holiday_ramadan_0": (4, 4, 44, 84),
    "holiday_ramadan_1": (6, 0, 44, 84),
    "holiday_ramadan_table": (4, 6, 48, 32),
    "holiday_eid_banner_0": (4, 7, 240, 48),
    "holiday_eid_banner_1": (4, 7, 240, 48),
    "eid_sheep_0": (4, 8, 54, 42),
    "eid_sheep_1": (4, 8, 54, 42),
    "holiday_cupcake": (5, 0, 42, 36),
    "holiday_eggs": (5, 1, 72, 48),
    "holiday_eggs_office": (5, 1, 48, 32),
    "holiday_easter_basket": (5, 2, 42, 36),
    "holiday_bouquet": (5, 3, 42, 60),
    "holiday_pumpkin": (5, 4, 42, 36),
    "holiday_bat": (5, 5, 42, 30),
    "holiday_flag": (5, 6, 48, 30),
    "holiday_firework_0": (5, 7, 48, 48),
    "holiday_firework_1": (5, 8, 48, 48),
    "holiday_moon": (6, 1, 52, 52),
    "holiday_wreath": (6, 2, 48, 48),
    "holiday_gifts": (6, 3, 48, 36),
    "holiday_cauldron": (6, 4, 42, 36),
    "holiday_pumpkin_alt": (6, 5, 42, 36),
    "holiday_party_hat": (6, 6, 45, 39),
    "holiday_flag_single": (6, 7, 48, 30),
    "holiday_firework_2": (6, 8, 48, 48),
    "pip_holiday_santa_0": (0, 2, 156, 192),
    "pip_holiday_santa_1": (0, 3, 156, 192),
    "pip_holiday_witch_0": (0, 4, 156, 192),
    "pip_holiday_witch_1": (0, 5, 156, 192),
    "pip_holiday_birthday_0": (0, 6, 156, 192),
    "pip_holiday_birthday_1": (0, 7, 156, 192),
    "pip_holiday_valentine": (0, 8, 156, 192),
    "pip_holiday_eid": (2, 4, 156, 192),
    "pip_holiday_birthday_cupcake": (2, 6, 156, 192),
    "pip_holiday_valentine_gift": (2, 7, 156, 192),
    "pip_holiday_ramadan": (2, 8, 156, 192),
    "pip_holiday_easter": (3, 3, 156, 192),
    "pip_holiday_sham": (3, 4, 156, 192),
}
STRETCH_ASSETS = {"holiday_eid_banner_0", "holiday_eid_banner_1"}


def _clean_cell(sheet, width, height, row, column, despill=False):
    x0 = round(column * width / SHEET_COLUMNS)
    x1 = round((column + 1) * width / SHEET_COLUMNS)
    y0 = round(row * height / SHEET_ROWS)
    y1 = round((row + 1) * height / SHEET_ROWS)
    cell_width = x1 - x0
    cell_height = y1 - y0
    cell = bytearray(cell_width * cell_height * 4)
    keyed = bytearray(cell_width * cell_height)
    bounds = [cell_width, cell_height, -1, -1]

    for y in range(cell_height):
        for x in range(cell_width):
            source_offset = ((y0 + y) * width + x0 + x) * 4
            red, green, blue, alpha = sheet[source_offset:source_offset + 4]
            if alpha == 0 or math.dist((red, green, blue), KEY_COLOR) <= KEY_DISTANCE:
                keyed[y * cell_width + x] = 1
                continue
            target_offset = (y * cell_width + x) * 4
            cell[target_offset:target_offset + 4] = bytes((red, green, blue, alpha))
            bounds[0] = min(bounds[0], x)
            bounds[1] = min(bounds[1], y)
            bounds[2] = max(bounds[2], x)
            bounds[3] = max(bounds[3], y)

    if despill:
        for y in range(cell_height):
            for x in range(cell_width):
                offset = (y * cell_width + x) * 4
                if cell[offset + 3] == 0:
                    continue
                near_key = any(
                    0 <= nx < cell_width
                    and 0 <= ny < cell_height
                    and keyed[ny * cell_width + nx]
                    for ny in range(y - 1, y + 2)
                    for nx in range(x - 1, x + 2)
                )
                if near_key:
                    red, green, blue = cell[offset:offset + 3]
                    cell[offset + 1] = min(green, max(red, blue) + 24)

    if bounds[2] < bounds[0] or bounds[3] < bounds[1]:
        raise ValueError(f"Sprite sheet cell row={row}, column={column} is empty")

    crop_width = bounds[2] - bounds[0] + 1
    crop_height = bounds[3] - bounds[1] + 1
    return cell, cell_width, bounds, crop_width, crop_height


def _fit_sprite(
    cell,
    cell_width,
    bounds,
    crop_width,
    crop_height,
    target_width,
    target_height,
    stretch=False,
    preserve_cell_scale=False,
):
    if preserve_cell_scale:
        left = 0
        top = 0
        crop_width = cell_width
        crop_height = len(cell) // (cell_width * 4)
        fitted_width = target_width
        fitted_height = target_height
        x_offset = 0
        y_offset = 0
    elif stretch:
        left, top, _, _ = bounds
        fitted_width = target_width
        fitted_height = target_height
        x_offset = 0
        y_offset = 0
    else:
        left, top, _, _ = bounds
        scale = min(target_width / crop_width, target_height / crop_height)
        fitted_width = max(1, round(crop_width * scale))
        fitted_height = max(1, round(crop_height * scale))
        x_offset = (target_width - fitted_width) // 2
        y_offset = (target_height - fitted_height) // 2
    output = bytearray(target_width * target_height * 4)

    for y in range(fitted_height):
        source_y = top + min(crop_height - 1, y * crop_height // fitted_height)
        for x in range(fitted_width):
            source_x = left + min(crop_width - 1, x * crop_width // fitted_width)
            source_offset = (source_y * cell_width + source_x) * 4
            target_offset = ((y + y_offset) * target_width + x + x_offset) * 4
            output[target_offset:target_offset + 4] = cell[source_offset:source_offset + 4]

    return output


def import_holiday_sheet(source: Path, output_dir: Path):
    if not source.is_file():
        raise FileNotFoundError(f"Holiday sprite sheet not found: {source}")

    with tempfile.TemporaryDirectory(prefix="pip-holiday-sprites-") as temp_dir:
        bmp_path = Path(temp_dir) / "holiday-sheet.bmp"
        subprocess.run(
            ["sips", "-s", "format", "bmp", str(source), "--out", str(bmp_path)],
            check=True,
            stdout=subprocess.DEVNULL,
        )
        sheet, width, height = load_bmp(str(bmp_path))

    expected_ratio = (SHEET_COLUMNS * 156) / (SHEET_ROWS * 192)
    if abs(width / height - expected_ratio) > 0.02:
        raise ValueError(
            f"Expected a 9x7 holiday sheet; received {width}x{height}"
        )

    output_dir.mkdir(parents=True, exist_ok=True)
    for name, (row, column, target_width, target_height) in ASSETS.items():
        cell, cell_width, bounds, crop_width, crop_height = _clean_cell(
            sheet, width, height, row, column, name.startswith("pip_holiday_")
        )
        sprite = _fit_sprite(
            cell,
            cell_width,
            bounds,
            crop_width,
            crop_height,
            target_width,
            target_height,
            name in STRETCH_ASSETS,
            name.startswith("pip_holiday_"),
        )
        save_png(sprite, target_width, target_height, str(output_dir / f"{name}.png"))

    print(f"Imported {len(ASSETS)} holiday sprites from {source}")


if __name__ == "__main__":
    root = Path(__file__).resolve().parent.parent
    source_path = Path(__file__).resolve().parent / "holiday_spritesheet_source.png"
    target_path = root / "assets" / "466x466-amazfit-active-2-round" / "sprites"
    import_holiday_sheet(source_path, target_path)
