#!/usr/bin/env python3
"""
Complete pure-Python pixel-art asset generator for the animated
Pip Pixel Pet — Amazfit Active 2 (Round) 466x466 Zepp OS 4.x watch face.

Outputs:
  - Layered skies:      bg/sky_<phase>.png (466x466, 4 phases)
  - Layered grounds:    bg/ground_<scene>_<phase>.png (466x200 transparent top!)
  - Drifting clouds:    sprites/cloud_lg.png, cloud_md.png, cloud_sm.png
  - Sun & moon:         sprites/sun.png, sprites/moon.png
  - Twinkling stars:    sprites/stars_0..2.png
  - Beach waves:        sprites/wave_0..2.png (3-frame animated shore!)
  - Weather / mood FX:  sprites/snow_0..2.png, confetti_0..2.png, fireflies_0..2.png
  - Pip animations:
      idle (4 frames):      pip_idle_0..3.png
      poke (4 frames):      pip_poke_0..3.png
      feed (10 frames):     pip_eat_0..9.png
      fetch (6 frames):     pip_fetch_0..5.png (tennis ball chase)
      belly (4 frames):     pip_belly_0..3.png (happy kick)
      trick (4 frames):     pip_trick_0..3.png (spin & paw wave)
      playdead (4 frames):  pip_playdead_0..3.png (sweat drop + limp flop)
      celebrate (4 frames): pip_celebrate_0..3.png (step goal dance)
      stretch (3 frames):   pip_stretch_0..2.png (morning yawn)
      droopy (2 frames):    pip_droopy_0..1.png (low battery)
      charge (3 frames):    pip_charge_0..2.png (charging sparkle)
      micro / look:         pip_micro_*, pip_look_left/right.png
      excited (3 frames):   pip_excited_0..2.png (HR >= 110 BPM)
      sleep (2 frames):     pip_sleep_0..1.png (23:00-06:59)
      AOD outline:          pip_aod.png
  - Props & outfits: tennis_ball, butterfly, mini_heart, rain,
      low_battery_icon, charge_bolt, outfit_sunglasses/umbrella/scarf,
      ui/nap_icon.png, ui/paw_icon.png
  - Contextual speech bubbles: bubble_say_*.png + watchface/speech_manifest.js
  - Dreaming bubbles:   sprites/dream_bone.png, sprites/dream_sheep.png
  - Animated holidays:
      Christmas:  hat_santa.png, holiday_tree_0..1.png
      Ramadan:    holiday_ramadan_0..1.png
      Eid:        holiday_eid_banner_0..1.png, eid_sheep_0..1.png
      Birthday:   hat_party.png
  - holiday_spritesheet_source.png supplies dressed Pip poses and themed props.
      Valentine:  holiday_heart.png, holiday_valentine_gift*.png
      Easter:     colorful holiday_eggs.png
      Ramadan:    holiday_ramadan_0..1.png, holiday_ramadan_table.png
  - High-res 300x300 master album photos + smoothly downsampled tilted Polaroid
    thumbnails (152x180, +6° tilt): photos/photo_0..N.png, photos/thumb_0..N.png
    (plus watchface/photo_manifest.js)
  - Tap-to-enlarge viewer & in-face settings overlay UI (rounded zoom frame,
    gear button, close/nav buttons, settings panel & labels)
  - Configurable HUD stat pixel icons & labels (hr/steps/calories/stress/spo2/
    battery/weather/Montreal TZ/Pip happiness)
  - Blocky pixel bitmap fonts & HUD icons
  - 466x466 preview_466.png & 314x314 icon.png
"""

import math
import os
import random
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))

from polaroid_helper import (
    PHOTO_INNER,
    PHOTO_MASTER_SIZE,
    POLAROID_H,
    POLAROID_W,
    blend_px,
    hex_c,
    lerp_c,
    load_bmp,
    load_image_square_via_sips,
    make_tilted_polaroid,
    save_png,
)
from import_holiday_spritesheet import import_holiday_sheet

# Must stay in sync with ALBUM_X / ALBUM_Y in watchface/index.js
ALBUM_X = 284
ALBUM_Y = 172

TARGET = "466x466-amazfit-active-2-round"
ASSETS_DIR = os.path.join(ROOT, "assets", TARGET)
PHOTOS_DIR = os.path.join(ASSETS_DIR, "photos")
SPRITES_DIR = os.path.join(ASSETS_DIR, "sprites")
BG_DIR = os.path.join(ASSETS_DIR, "bg")
FONT_DIR = os.path.join(ASSETS_DIR, "font")
UI_DIR = os.path.join(ASSETS_DIR, "ui")
SETTINGS_DIR = os.path.join(UI_DIR, "settings")
MANIFEST_PATH = os.path.join(ROOT, "watchface", "photo_manifest.js")
DOG_SPRITESHEET_PATH = os.path.join(ROOT, "scripts", "dog_spritesheet_source.png")
HOLIDAY_SPRITESHEET_PATH = os.path.join(ROOT, "scripts", "holiday_spritesheet_source.png")

DEFAULT_REF_IMAGE = os.path.join(
    os.path.expanduser("~"),
    ".gemini", "antigravity", "brain",
    "9e0da5a8-7bfe-4c08-a690-9f03b94e1456",
    ".user_uploaded",
    "media_1798553890253_478072cd.jpg",
)

TRANSPARENT = (0, 0, 0, 0)


# ---------------------------------------------------------------------------
# Lightweight RGBA Pixel Canvas
# ---------------------------------------------------------------------------

class Canvas:
    def __init__(self, w, h, fill=TRANSPARENT):
        self.w = w
        self.h = h
        self.buf = bytearray(fill) * (w * h)

    def copy(self):
        c = Canvas.__new__(Canvas)
        c.w = self.w
        c.h = self.h
        c.buf = bytearray(self.buf)
        return c

    def get(self, x, y):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 4
            return (self.buf[i], self.buf[i + 1], self.buf[i + 2], self.buf[i + 3])
        return TRANSPARENT

    def set(self, x, y, c, blend=True):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 4
            if blend and c[3] < 255:
                if c[3] == 0:
                    return
                dst = (self.buf[i], self.buf[i + 1], self.buf[i + 2], self.buf[i + 3])
                c = blend_px(dst, c)
            self.buf[i] = c[0]
            self.buf[i + 1] = c[1]
            self.buf[i + 2] = c[2]
            self.buf[i + 3] = c[3]

    def rect(self, x, y, w, h, c, blend=True):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.w, x + w)
        y1 = min(self.h, y + h)
        if not blend or c[3] == 255:
            row = bytes(c) * max(0, x1 - x0)
            for yy in range(y0, y1):
                i = (yy * self.w + x0) * 4
                self.buf[i:i + len(row)] = row
        else:
            for yy in range(y0, y1):
                for xx in range(x0, x1):
                    self.set(xx, yy, c, True)

    def circle(self, cx, cy, r, c, fill=True, blend=True):
        r2 = r * r
        for y in range(int(math.floor(cy - r)), int(math.ceil(cy + r)) + 1):
            for x in range(int(math.floor(cx - r)), int(math.ceil(cx + r)) + 1):
                d2 = (x - cx) ** 2 + (y - cy) ** 2
                if fill and d2 <= r2:
                    self.set(x, y, c, blend)
                elif not fill and abs(d2 - r2) <= max(r, 1.0):
                    self.set(x, y, c, blend)

    def ellipse(self, cx, cy, rx, ry, c, blend=True):
        for y in range(int(math.floor(cy - ry)), int(math.ceil(cy + ry)) + 1):
            for x in range(int(math.floor(cx - rx)), int(math.ceil(cx + rx)) + 1):
                dx = (x - cx) / rx if rx else 0
                dy = (y - cy) / ry if ry else 0
                if dx * dx + dy * dy <= 1.0:
                    self.set(x, y, c, blend)

    def blit(self, src, dx, dy, blend=True):
        for sy in range(src.h):
            yy = dy + sy
            if yy < 0 or yy >= self.h:
                continue
            for sx in range(src.w):
                xx = dx + sx
                if xx < 0 or xx >= self.w:
                    continue
                si = (sy * src.w + sx) * 4
                a = src.buf[si + 3]
                if a == 0:
                    continue
                self.set(xx, yy, (src.buf[si], src.buf[si + 1], src.buf[si + 2], a), blend)

    def scale_nearest(self, factor):
        if factor == 1:
            return self.copy()
        out = Canvas(self.w * factor, self.h * factor)
        for y in range(self.h):
            for x in range(self.w):
                i = (y * self.w + x) * 4
                px = bytes(self.buf[i:i + 4])
                if px[3] == 0:
                    continue
                span = px * factor
                for dy in range(factor):
                    oi = ((y * factor + dy) * out.w + x * factor) * 4
                    out.buf[oi:oi + len(span)] = span
        return out

    def resize_bilinear(self, nw, nh):
        out = Canvas(nw, nh)
        for y in range(nh):
            fy = (y + 0.5) * self.h / nh - 0.5
            y0 = max(0, min(self.h - 1, int(math.floor(fy))))
            y1 = min(self.h - 1, y0 + 1)
            wy = max(0.0, min(1.0, fy - y0))
            for x in range(nw):
                fx = (x + 0.5) * self.w / nw - 0.5
                x0 = max(0, min(self.w - 1, int(math.floor(fx))))
                x1 = min(self.w - 1, x0 + 1)
                wx = max(0.0, min(1.0, fx - x0))
                top = lerp_c(self.get(x0, y0), self.get(x1, y0), wx)
                bot = lerp_c(self.get(x0, y1), self.get(x1, y1), wx)
                oi = (y * nw + x) * 4
                out.buf[oi:oi + 4] = bytes(lerp_c(top, bot, wy))
        return out

    def save_png(self, path):
        save_png(self.buf, self.w, self.h, path)


def from_grid(rows, palette):
    c = Canvas(max(len(r) for r in rows), len(rows))
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch in palette:
                c.set(x, y, palette[ch], False)
    return c


def add_outline(canvas, color):
    out = canvas.copy()
    for y in range(canvas.h):
        for x in range(canvas.w):
            if canvas.get(x, y)[3] > 0:
                continue
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                if canvas.get(x + dx, y + dy)[3] > 0:
                    out.set(x, y, color, False)
                    break
    return out


# ---------------------------------------------------------------------------
# Color Palettes
# ---------------------------------------------------------------------------

SKY_PALETTES = {
    "sunrise": [hex_c("#3C4F82"), hex_c("#696EA6"), hex_c("#B484A8"), hex_c("#EB9E91"), hex_c("#FBC896"), hex_c("#FDE5B6")],
    "day": [hex_c("#58B7E8"), hex_c("#74C7EE"), hex_c("#92D5F4"), hex_c("#AFE2F8"), hex_c("#CAF0FB"), hex_c("#DCF6FD")],
    "sunset": [hex_c("#2C3566"), hex_c("#634176"), hex_c("#A94E78"), hex_c("#E26D5C"), hex_c("#F59B5E"), hex_c("#FCD082")],
    "night": [hex_c("#0A1324"), hex_c("#101D35"), hex_c("#162745"), hex_c("#1E3357"), hex_c("#27416B"), hex_c("#314F7E")],
}

PIP_PALETTE = {
    ".": TRANSPARENT,
    "O": hex_c("#0D0E12"),
    "B": hex_c("#181818"),
    "K": hex_c("#26282E"),
    "C": hex_c("#383D45"),
    "L": hex_c("#525864"),
    "E": hex_c("#0A0A0D"),
    "W": hex_c("#FFFFFF"),
    "M": hex_c("#5A3E31"),
    "N": hex_c("#7B5744"),
    "P": hex_c("#E8778E"),
    "Q": hex_c("#F6A4B6"),
    "R": hex_c("#D9433B"),
    "D": hex_c("#A82B24"),
    "S": hex_c("#F0675E"),
    "H": hex_c("#1E1E22"),
    "G": hex_c("#3A3D45"),
    "A": hex_c("#C8CFD8"),
    "Y": hex_c("#FFE169"),
    "T": hex_c("#F4EBD9"),
    "U": hex_c("#D6C6AC"),
}


# ---------------------------------------------------------------------------
# 1. Layered Sky & Transparent Ground Assets
# ---------------------------------------------------------------------------

def draw_sky_gradient(c, phase, max_y):
    bands = SKY_PALETTES[phase]
    n = len(bands)
    band_h = max_y / n
    for y in range(max_y):
        idx = min(n - 1, int(y / band_h))
        pos = y - idx * band_h
        if idx > 0 and pos < 1.2:
            prev_c, curr_c = bands[idx - 1], bands[idx]
            for x in range(c.w):
                c.set(x, y, curr_c if (x + y) % 2 == 0 else prev_c, False)
        else:
            c.rect(0, y, c.w, 1, bands[idx], False)


def generate_layered_skies():
    for phase in ("sunrise", "day", "sunset", "night"):
        c = Canvas(233, 233)
        draw_sky_gradient(c, phase, 233)
        # Subtle static deep-space stars on night sky (twinkling stars sit on top layer!)
        if phase == "night":
            rng = random.Random(101)
            for _ in range(20):
                sx, sy = rng.randint(24, 209), rng.randint(18, 128)
                c.set(sx, sy, hex_c("#6B82A8"), False)
        c.scale_nearest(2).save_png(os.path.join(BG_DIR, f"sky_{phase}.png"))


def generate_office_scene():
    room = Canvas(233, 233, hex_c("#F4F3EE"))
    ink = hex_c("#292A32")
    navy = hex_c("#1F2A3D")
    yellow = hex_c("#FFD400")
    wood = hex_c("#E6BF8E")
    wood_shade = hex_c("#D6AA75")
    green = hex_c("#5FE08A")

    # A warm desk setup with a chart monitor, plant, shelf, and mug.
    room.rect(71, 17, 91, 3, yellow, False)
    room.rect(66, 20, 101, 2, hex_c("#E0B800"), False)
    room.rect(6, 92, 84, 2, wood_shade, False)
    room.rect(7, 91, 82, 1, hex_c("#F5D7A5"), False)

    # Desk front and top.
    room.rect(0, 161, 233, 72, wood, False)
    room.rect(0, 157, 233, 5, hex_c("#F5D7A5"), False)
    room.rect(0, 162, 233, 3, wood_shade, False)
    room.rect(0, 180, 233, 2, hex_c("#C89560"), False)
    for x in range(17, 233, 23):
        room.rect(x, 166, 2, 66, wood_shade, False)
    room.rect(20, 184, 58, 2, hex_c("#EFD0A0"), False)
    room.rect(20, 188, 58, 2, hex_c("#EFD0A0"), False)

    # Monitor and stand.
    room.rect(9, 106, 54, 35, ink, False)
    room.rect(12, 109, 48, 29, navy, False)
    room.rect(15, 112, 42, 23, hex_c("#263A4D"), False)
    for x, y in ((20, 129), (25, 126), (30, 128), (35, 120), (40, 123), (45, 115), (50, 117)):
        room.rect(x, y, 3, 2, green, False)
    room.rect(31, 141, 9, 10, hex_c("#BFC2C9"), False)
    room.rect(24, 151, 23, 3, hex_c("#D6D9E2"), False)
    room.rect(14, 155, 40, 2, ink, False)

    # Desk plant.
    room.rect(77, 145, 22, 10, hex_c("#C78455"), False)
    room.rect(80, 142, 16, 4, hex_c("#9D613F"), False)
    for x, y, w, h in ((72, 128, 9, 12), (81, 121, 9, 20), (91, 127, 10, 14),
                       (78, 117, 8, 10), (89, 117, 8, 11), (97, 133, 6, 8)):
        room.rect(x, y, w, h, hex_c("#4F9A5C"), False)
    room.rect(83, 122, 5, 8, hex_c("#7CC487"), False)

    # A small mug on the clear side of the desk.
    room.rect(195, 147, 13, 9, hex_c("#FFFDF6"), False)
    room.rect(197, 144, 9, 4, hex_c("#FFD400"), False)
    room.rect(208, 149, 4, 4, hex_c("#FFFDF6"), False)

    room.scale_nearest(2).save_png(os.path.join(BG_DIR, "office.png"))


def draw_pixel_flower(c, x, y, petal_col, center_col, stem_col):
    c.set(x, y, stem_col, False)
    c.set(x, y - 1, stem_col, False)
    c.set(x, y - 4, petal_col, False)
    c.set(x, y - 2, petal_col, False)
    c.set(x - 1, y - 3, petal_col, False)
    c.set(x + 1, y - 3, petal_col, False)
    c.set(x, y - 3, center_col, False)


def generate_layered_grounds():
    # Ground layer sits at y=266..466 (height 200px = 100 virtual rows x 2)
    # Top sky area stays 100% transparent so drifting clouds/sun/stars sit behind horizon cleanly!
    gw, gh = 233, 100
    for scene in ("meadow", "beach", "camp", "snow"):
        for phase in ("sunrise", "day", "sunset", "night"):
            c = Canvas(gw, gh)
            is_night = phase == "night"
            is_sunset = phase == "sunset"
            is_sunrise = phase == "sunrise"

            if scene in ("meadow", "snow"):
                snow = scene == "snow"
                if snow:
                    top_c = hex_c("#B8CBE0") if is_night else hex_c("#F4FAFF")
                    mid_c = hex_c("#8EA7C4") if is_night else hex_c("#DCEBFA")
                    bot_c = hex_c("#6982A3") if is_night else hex_c("#BBD3EC")
                    tuft_c = hex_c("#758FAD") if is_night else hex_c("#C8DDF2")
                    dark_edge = hex_c("#4C6482") if is_night else hex_c("#9AB9D9")
                elif is_night:
                    top_c, mid_c, bot_c, tuft_c, dark_edge = (
                        hex_c("#264234"), hex_c("#1E362B"), hex_c("#15271F"), hex_c("#335743"), hex_c("#112019")
                    )
                elif is_sunset:
                    top_c, mid_c, bot_c, tuft_c, dark_edge = (
                        hex_c("#7DA352"), hex_c("#668B44"), hex_c("#4D6E33"), hex_c("#95BA64"), hex_c("#3D5927")
                    )
                elif is_sunrise:
                    top_c, mid_c, bot_c, tuft_c, dark_edge = (
                        hex_c("#8AB85C"), hex_c("#72A04A"), hex_c("#58813A"), hex_c("#A3CE70"), hex_c("#46692D")
                    )
                else:
                    top_c, mid_c, bot_c, tuft_c, dark_edge = (
                        hex_c("#89C256"), hex_c("#69A744"), hex_c("#4F8B36"), hex_c("#A2D66A"), hex_c("#3E7129")
                    )

                for x in range(gw):
                    hy = 15 + int(round(math.sin((x + 15) * 0.025) * 4 + math.cos(x * 0.05) * 2))
                    if (x * 7) % 13 == 0:
                        c.set(x, hy - 1, tuft_c, False)
                        c.set(x, hy - 2, tuft_c, False)
                    for y in range(hy, gh):
                        dy = y - hy
                        if dy < 16:
                            c.set(x, y, top_c, False)
                        elif dy < 38:
                            c.set(x, y, mid_c if (dy > 18 or (x + y) % 2 == 0) else top_c, False)
                        elif dy < 60:
                            c.set(x, y, bot_c if (dy > 40 or (x + y) % 2 == 0) else mid_c, False)
                        else:
                            c.set(x, y, dark_edge if (dy > 62 or (x + y) % 3 == 0) else bot_c, False)

                rng = random.Random(42 if not snow else 99)
                for _ in range(36):
                    tx, ty = rng.randint(18, gw - 18), rng.randint(19, gh - 20)
                    c.set(tx, ty, tuft_c, False)
                    c.set(tx - 1, ty - 1, tuft_c, False)
                    c.set(tx + 1, ty - 1, tuft_c, False)

                if not snow:
                    petal = hex_c("#DDE8F2") if is_night else hex_c("#FFFDF6")
                    center = hex_c("#E2A43B") if is_night else hex_c("#F7B538")
                    stem = hex_c("#1D3928") if is_night else hex_c("#3C7029")
                    for fx, fy in ((48, 32), (56, 40), (38, 45), (178, 39), (186, 32), (168, 47), (74, 25), (156, 25)):
                        draw_pixel_flower(c, fx, fy, petal, center, stem)

            elif scene == "beach":
                if is_night:
                    sea_d, sand_t, sand_m, sand_b = hex_c("#132F54"), hex_c("#A6926E"), hex_c("#8E7A58"), hex_c("#736143")
                elif is_sunset:
                    sea_d, sand_t, sand_m, sand_b = hex_c("#2C5D8A"), hex_c("#EBC58C"), hex_c("#D7AF74"), hex_c("#BD945C")
                else:
                    sea_d, sand_t, sand_m, sand_b = hex_c("#1E7EC2"), hex_c("#F5DCA0"), hex_c("#E8C882"), hex_c("#D4AF66")
                # Deep sea base behind animated wave sprite overlay
                c.rect(0, 6, gw, 20, sea_d, False)
                for x in range(gw):
                    shore = 22 + int(round(math.sin(x * 0.06) * 2))
                    for y in range(shore, gh):
                        dy = y - shore
                        if dy < 16:
                            c.set(x, y, sand_t, False)
                        elif dy < 38:
                            c.set(x, y, sand_m if (dy > 18 or (x + y) % 2 == 0) else sand_t, False)
                        else:
                            c.set(x, y, sand_b if (dy > 40 or (x + y) % 3 == 0) else sand_m, False)
                rng = random.Random(7)
                for _ in range(42):
                    c.set(rng.randint(15, gw - 15), rng.randint(27, gh - 18), sand_b, False)
                c.rect(50, 40, 5, 3, hex_c("#F49AAF"))
                c.rect(51, 39, 3, 1, hex_c("#FAD0D9"))
                for dx, dy in ((0, 0), (-1, 0), (1, 0), (0, -1), (0, 1), (-2, 1), (2, 1)):
                    c.set(174 + dx, 41 + dy, hex_c("#F06D51"))

            elif scene == "camp":
                hill_back = hex_c("#182B2E") if is_night else hex_c("#476F4F")
                grass_top = hex_c("#213D31") if is_night else hex_c("#59884B")
                grass_bot = hex_c("#14261E") if is_night else hex_c("#3C6233")
                pine_c = hex_c("#102124") if is_night else hex_c("#2D4F3B")
                trunk_c = hex_c("#3B281E")
                for px, ph in ((32, 22), (52, 28), (72, 18), (168, 22), (186, 28), (205, 19)):
                    base_y = 24
                    c.rect(px - 1, base_y - 4, 3, 5, trunk_c)
                    for row in range(ph - 4):
                        w = max(1, (row * 2) // 3 + 1)
                        if row % 6 == 0 and row > 4:
                            w = max(1, w - 3)
                        c.rect(px - w // 2, base_y - ph + row, w, 1, pine_c)
                for x in range(gw):
                    hy = 20 + int(round(math.cos(x * 0.03) * 3))
                    for y in range(hy, gh):
                        dy = y - hy
                        c.set(x, y, hill_back if dy < 3 else (grass_top if dy < 24 else (grass_bot if (dy > 27 or (x + y) % 2 == 0) else grass_top)), False)
                # Cozy campfire logs (animated flame sits in sprites/campfire_*.png!)
                fx, fy = 56, 44
                c.rect(fx - 6, fy, 12, 2, hex_c("#5B3A24"))
                c.rect(fx - 4, fy - 1, 8, 2, hex_c("#754B2E"))
                # Lantern post
                c.rect(182, 24, 2, 16, hex_c("#4D3525"))
                c.rect(180, 20, 6, 5, hex_c("#2B2E36"))
                c.rect(181, 21, 4, 3, hex_c("#FFD166"))

            c.scale_nearest(2).save_png(os.path.join(BG_DIR, f"ground_{scene}_{phase}.png"))


# ---------------------------------------------------------------------------
# 2. Animated Sky, Wave, Fire, Snow, Confetti & Firefly Overlays
# ---------------------------------------------------------------------------

def generate_animated_env():
    # Sun (60x60)
    sun = Canvas(30, 30)
    sun.circle(14.5, 14.5, 7.2, hex_c("#FFD038"))
    sun.circle(14.5, 14.5, 6.1, hex_c("#FFE156"))
    sun.circle(13.5, 13.5, 3.5, hex_c("#FFF5A5"))
    for rx, ry, rw, rh in ((14, 2, 2, 4), (14, 24, 2, 4), (2, 14, 4, 2), (24, 14, 4, 2),
                           (6, 6, 2, 2), (22, 6, 2, 2), (6, 22, 2, 2), (22, 22, 2, 2)):
        sun.rect(rx, ry, rw, rh, hex_c("#FFD038"))
    sun.scale_nearest(2).save_png(os.path.join(SPRITES_DIR, "sun.png"))

    # Crescent Moon (52x52)
    moon = Canvas(26, 26)
    for y in range(26):
        for x in range(26):
            if (x - 12.5) ** 2 + (y - 12.5) ** 2 <= 8.8 ** 2 and (x - 16.5) ** 2 + (y - 10.5) ** 2 >= 7.2 ** 2:
                moon.set(x, y, hex_c("#FFF4B8") if x < 13 else hex_c("#EBD483"))
    for dx, dy in ((0, 0), (-1, 0), (1, 0), (0, -1), (0, 1)):
        moon.set(20 + dx, 8 + dy, hex_c("#FFFFFF"))
    moon.scale_nearest(2).save_png(os.path.join(SPRITES_DIR, "moon.png"))
    for phase in range(16):
        angle = (phase / 16) * math.tau
        lunar = Canvas(26, 26)
        for y in range(26):
            for x in range(26):
                nx = (x - 12.5) / 10.5
                ny = (y - 12.5) / 10.5
                radius = nx * nx + ny * ny
                if radius > 1:
                    continue
                nz = math.sqrt(max(0, 1 - radius))
                illuminated = nx * math.sin(angle) - nz * math.cos(angle) > 0
                if illuminated:
                    shade = "#FFF4B8" if y < 12 else "#EBD483"
                    lunar.set(x, y, hex_c(shade))
        lunar.scale_nearest(2).save_png(os.path.join(SPRITES_DIR, f"moon_{phase}.png"))

    # 3 distinct clouds for layered drifting parallax
    def make_cloud(w, h, bumps):
        cl = Canvas(w, h)
        for cx, cy, rx, ry in bumps:
            cl.ellipse(cx, cy, rx, ry, hex_c("#FFFFFF"))
        for y in range(h - 3, h):
            for x in range(w):
                if cl.get(x, y)[3] > 0:
                    cl.set(x, y, hex_c("#E2F2FA"))
        return cl.scale_nearest(2)

    make_cloud(42, 16, [(11, 10, 8, 5), (21, 7, 9, 6), (31, 10, 8, 5), (21, 11, 17, 4)]).save_png(os.path.join(SPRITES_DIR, "cloud_lg.png"))
    make_cloud(36, 14, [(9, 9, 7, 4), (18, 6, 8, 5), (27, 9, 7, 4), (18, 10, 14, 3)]).save_png(os.path.join(SPRITES_DIR, "cloud_md.png"))
    make_cloud(28, 12, [(8, 8, 5, 4), (14, 5, 6, 4), (20, 8, 5, 3), (14, 9, 10, 2)]).save_png(os.path.join(SPRITES_DIR, "cloud_sm.png"))

    # 3-frame Twinkling Stars (466x220)
    star_pts = [(46, 36), (82, 22), (168, 28), (192, 54), (60, 74), (154, 70), (112, 18), (138, 42), (36, 58), (182, 86), (92, 88), (206, 38)]
    for f in range(3):
        st = Canvas(233, 110)
        for i, (sx, sy) in enumerate(star_pts):
            mode = (i + f) % 3
            if mode == 0:
                st.set(sx, sy, hex_c("#FFFFFF"))
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    st.set(sx + dx, sy + dy, hex_c("#D4E6FF", 210))
            elif mode == 1:
                st.set(sx, sy, hex_c("#C8DCF8"))
            else:
                st.set(sx, sy, hex_c("#6B82A8", 160))
        st.scale_nearest(2).save_png(os.path.join(SPRITES_DIR, f"stars_{f}.png"))

    # 3-frame Animated Beach Waves (466x48)
    for f in range(3):
        wv = Canvas(233, 24)
        foam = hex_c("#F4FCFF")
        crest = hex_c("#58B9EC")
        shift = f * 6
        for x in range(233):
            y_foam = 14 + int(round(math.sin((x + shift) * 0.12) * 1.5)) + (1 if f == 1 else 0)
            wv.rect(x, y_foam, 1, 2, foam, False)
            if (x + shift) % 16 < 5:
                wv.rect(x, 6 + ((x // 16 + f) % 3) * 2, 1, 1, foam, False)
            if (x + shift + 8) % 14 < 4:
                wv.rect(x, 10 + (f % 2), 1, 1, crest, False)
        wv.scale_nearest(2).save_png(os.path.join(SPRITES_DIR, f"wave_{f}.png"))

    # 2-frame Animated Campfire Flame (40x48)
    for f in range(2):
        cf = Canvas(20, 24)
        fx, fy = 10, 18
        for r, a in ((9, 32 if f == 0 else 44), (6, 52 if f == 0 else 64)):
            cf.circle(fx, fy - 4, r, (255, 168, 66, a), fill=True, blend=True)
        cf.rect(fx - 3, fy - 5, 6, 5, hex_c("#EB5E28"))
        cf.rect(fx - 2 + (1 if f else 0), fy - 9, 4, 5, hex_c("#F79D1E"))
        cf.rect(fx - 1, fy - (11 if f else 10), 2, 3, hex_c("#FFE169"))
        cf.rect(fx - 1, fy - 4, 2, 3, hex_c("#FFF4B8"))
        cf.scale_nearest(2).save_png(os.path.join(SPRITES_DIR, f"campfire_{f}.png"))

    # 3-frame Falling Snow overlay (466x360)
    rng_s = random.Random(2026)
    base_flakes = [(rng_s.randint(10, 223), rng_s.randint(6, 174), rng_s.choice([1, 1, 2])) for _ in range(34)]
    for f in range(3):
        sn = Canvas(233, 180)
        for i, (bx, by, sz) in enumerate(base_flakes):
            sx = (bx + f * 3 + (i % 3)) % 233
            sy = (by + f * 18) % 180
            sn.rect(sx, sy, sz, sz, hex_c("#FFFFFF", 220 if sz == 2 else 175))
        sn.scale_nearest(2).save_png(os.path.join(SPRITES_DIR, f"snow_{f}.png"))

    # 3-frame Falling Birthday Confetti overlay (466x360)
    conf_colors = [hex_c("#F72585"), hex_c("#FFD94A"), hex_c("#4CC9F0"), hex_c("#80ED99"), hex_c("#FF7F51")]
    rng_c = random.Random(777)
    base_conf = [(rng_c.randint(14, 219), rng_c.randint(10, 168), rng_c.choice(conf_colors)) for _ in range(28)]
    for f in range(3):
        cf = Canvas(233, 180)
        for i, (bx, by, col) in enumerate(base_conf):
            sx = (bx + (f * 4 if i % 2 == 0 else -f * 3)) % 233
            sy = (by + f * 16) % 180
            cf.rect(sx, sy, 2, 1 if (i + f) % 2 == 0 else 2, col)
        cf.scale_nearest(2).save_png(os.path.join(SPRITES_DIR, f"confetti_{f}.png"))

    # 3-frame New Year fireworks, kept behind the photo and foreground UI.
    bursts = [(58, 48), (167, 68), (112, 123)]
    firework_colors = [hex_c("#FFD94A"), hex_c("#F72585"), hex_c("#4CC9F0"), hex_c("#FFF4B8")]
    for f in range(3):
        fw = Canvas(233, 180)
        for burst_index, (cx, cy) in enumerate(bursts):
            for ray in range(12):
                angle = math.tau * ray / 12 + f * 0.12
                radius = 9 + ((ray + f + burst_index) % 4) * 3
                x = round(cx + math.cos(angle) * radius)
                y = round(cy + math.sin(angle) * radius)
                color = firework_colors[(ray + burst_index + f) % len(firework_colors)]
                fw.rect(x, y, 2 if ray % 3 else 1, 2 if ray % 3 else 1, color, False)
            fw.set(cx, cy, hex_c("#FFFFFF"), False)
        fw.scale_nearest(2).save_png(os.path.join(SPRITES_DIR, f"fireworks_{f}.png"))

    # 3-frame Night Fireflies overlay (466x200, floats gently above grass!)
    fly_pts = [(48, 22), (82, 46), (112, 18), (154, 42), (186, 26), (68, 62), (168, 60), (96, 36)]
    for f in range(3):
        ff = Canvas(233, 100)
        for i, (bx, by) in enumerate(fly_pts):
            dx = [0, 3, -2][(f + i) % 3]
            dy = [0, -2, 2][(f + i) % 3]
            glow_on = (f + i) % 3 != 2
            if glow_on:
                ff.circle(bx + dx, by + dy, 3.0, (255, 232, 110, 65), fill=True)
                ff.rect(bx + dx, by + dy, 1, 1, hex_c("#FFF8B8"))
        ff.scale_nearest(2).save_png(os.path.join(SPRITES_DIR, f"fireflies_{f}.png"))


# ---------------------------------------------------------------------------
# 3. Pip Multi-Frame Animations (52x48 -> 156x144 nearest 3x)
# ---------------------------------------------------------------------------

def _draw_soft_shadow(canvas, x0, x1, y, alpha=68):
    for x in range(x0, x1):
        canvas.set(x, y, (20, 42, 22, alpha), True)
    for x in range(x0 + 2, x1 - 2):
        canvas.set(x, y + 1, (20, 42, 22, int(alpha * 0.55)), True)


def _base_pip(tail_mode="up", eyes="open", mouth="happy", ears="normal", body_bob=0, jump=0,
              bone_pos=None, bone_size="full", crumbs=None, prop_pos=None, prop_kind="bone",
              tilt=0, wave_paw=False, sweat=False, blink_puff=False):
    c = Canvas(52, 48)
    P = PIP_PALETTE

    def curly_blob(cx, cy, rx, ry, seed=1, highlight=True):
        for y in range(int(math.floor(cy - ry)) - 1, int(math.ceil(cy + ry)) + 2):
            for x in range(int(math.floor(cx - rx)) - 1, int(math.ceil(cx + rx)) + 2):
                dx, dy = (x - cx) / rx, (y - cy) / ry
                wob = 0.06 * math.sin(math.atan2(dy, dx) * 6 + seed)
                if dx * dx + dy * dy <= (1.0 + wob) ** 2:
                    c.set(x, y, P["B"], False)
        if not highlight:
            return
        rng = random.Random(seed)
        for _ in range(max(4, int((rx * ry) * 0.30))):
            ang = rng.uniform(0, math.tau)
            dist = rng.uniform(0.15, 0.78)
            tx = int(round(cx + math.cos(ang) * rx * dist))
            ty = int(round(cy + math.sin(ang) * ry * dist))
            col = P["L"] if ty < cy - ry * 0.32 else P["C"]
            c.set(tx, ty, col, False)
            if rng.random() > 0.35:
                c.set(tx + 1, ty, col, False)
            if ty < cy and rng.random() > 0.55:
                c.set(tx, ty + 1, P["K"], False)

    by = body_bob - jump
    # Tail
    if tail_mode == "up":
        curly_blob(37.5, 34.5 + by, 2.8, 3.0, seed=11)
        curly_blob(39.5, 31.0 + by, 2.3, 2.6, seed=12)
        curly_blob(40.2, 28.0 + by, 1.8, 1.9, seed=13)
    elif tail_mode == "wag":
        curly_blob(38.0, 34.8 + by, 2.8, 3.0, seed=14)
        curly_blob(41.0, 32.0 + by, 2.4, 2.5, seed=15)
        curly_blob(43.2, 29.8 + by, 1.9, 1.9, seed=16)
    elif tail_mode == "bigwag":
        curly_blob(38.0, 33.8 + by, 2.8, 3.0, seed=17)
        curly_blob(41.2, 29.8 + by, 2.4, 2.8, seed=18)
        curly_blob(43.5, 26.8 + by, 2.0, 2.1, seed=19)
    elif tail_mode == "left":
        curly_blob(37.0, 33.8 + by, 2.8, 3.0, seed=20)
        curly_blob(38.0, 29.8 + by, 2.3, 2.6, seed=23)
        curly_blob(38.2, 27.0 + by, 1.8, 1.9, seed=24)
    elif tail_mode == "down":
        curly_blob(36.5, 37.0 + by, 2.6, 2.8, seed=27)
        curly_blob(38.8, 39.4 + by, 2.1, 2.2, seed=28)
        curly_blob(39.8, 41.2 + by, 1.6, 1.7, seed=29)

    # Back haunch & torso & neck bridge
    curly_blob(31.2, 36.2 + by, 6.2, 5.8, seed=21)
    curly_blob(33.2, 41.2 - jump, 3.3, 1.8, seed=22)
    curly_blob(24.5, 33.2 + by, 8.2, 7.6, seed=25)
    curly_blob(23.0, 26.2 + by, 7.4, 4.4, seed=26)

    # Red-and-black mesh chest harness
    for y in range(28 + by, 38 + by):
        half_w = 4 if y < 35 + by else 3
        for x in range(22 - half_w, 22 + half_w + 1):
            c.set(x, y, P["G"] if ((x + y) % 2 == 0) else P["H"], False)

    for x, y in ((16, 26), (17, 27), (18, 28), (19, 28), (20, 29), (21, 29), (22, 29),
                 (23, 29), (24, 29), (25, 28), (26, 28), (27, 27), (28, 26), (29, 25), (30, 25)):
        c.set(x, y + by, P["R"], False)
        c.set(x, y + 1 + by, P["D"], False)
    for x, y in ((18, 28), (21, 29), (24, 29), (27, 27), (29, 25)):
        c.set(x, y + by, P["S"], False)
    for x, y in ((29, 26), (29, 27), (28, 28), (28, 29), (28, 30), (28, 31), (28, 32), (28, 33)):
        c.set(x, y + by, P["R"], False)
        c.set(x + 1, y + by, P["D"], False)
    for x in range(26, 33):
        c.set(x, 33 + by, P["R"], False)
        c.set(x, 34 + by, P["D"], False)
    for i in range(8):
        y = 29 + i + by
        c.set(17 + i // 2, y, P["R"], False)
        c.set(17 + i // 2, y + 1, P["D"], False)
        c.set(26 - i // 2, y, P["R"], False)
    c.set(21, 36 + by, P["A"], False)
    c.set(22, 36 + by, P["A"], False)
    c.set(28, 33 + by, P["A"], False)

    # Front legs & paws
    curly_blob(18.5, 38.6 - jump, 2.8, 4.0, seed=31)
    curly_blob(25.2, 38.8 - jump, 2.9, 3.9, seed=32)
    for y in range(39 - jump, 43 - jump):
        c.set(22, y, P["O"], False)
    for px in (17, 19, 24, 26):
        c.set(px, 41 - jump, P["C"], False)
    if wave_paw:
        # Raised front paw waving hello / mid-trick
        curly_blob(15.0, 32.0 - jump + by, 2.6, 4.2, seed=35)
        c.set(14, 28 - jump + by, P["C"], False)
        c.set(15, 28 - jump + by, P["C"], False)

    # Floppy ears & curly head
    ear_lift = -2 if ears == "lifted" else (1 if ears == "droop" else 0)
    curly_blob(10.8, 19.0 + ear_lift + by - tilt, 4.2, 6.4, seed=41)
    curly_blob(33.2, 19.2 + ear_lift + by + tilt, 4.3, 6.4, seed=42)
    curly_blob(22 + tilt, 14.8 + by, 9.5, 8.6, seed=51)
    curly_blob(18.8 + tilt, 8.8 + by, 4.3, 3.0, seed=52)
    curly_blob(25.0 + tilt, 8.6 + by, 4.3, 3.0, seed=53)
    curly_blob(15.2 + tilt, 18.8 + by, 4.0, 3.5, seed=54)
    curly_blob(28.8 + tilt, 18.8 + by, 3.9, 3.5, seed=55)

    # Warm brown muzzle & glossy nose
    for y in range(17 + by, 24 + by):
        for x in range(17, 26):
            if ((x - 21) / 4.2) ** 2 + ((y - (20.1 + by)) / 3.3) ** 2 <= 1.0:
                c.set(x, y, P["N"] if (y == 18 + by and x in (19, 20, 22, 23)) else P["M"], False)
    for x in range(19, 24):
        c.set(x, 23 + by, P["K"], False)
    c.rect(20, 18 + by, 3, 2, P["E"], False)
    c.set(20, 18 + by, P["L"], False)

    # Eyes
    if eyes == "open":
        c.rect(16, 15 + by, 2, 2, P["E"], False); c.set(16, 15 + by, P["W"], False)
        c.rect(25, 15 + by, 2, 2, P["E"], False); c.set(25, 15 + by, P["W"], False)
    elif eyes == "blink":
        c.rect(16, 16 + by, 2, 1, P["E"], False)
        c.rect(25, 16 + by, 2, 1, P["E"], False)
    elif eyes == "happy":
        for ox in (16, 25):
            c.set(ox - 1, 16 + by, P["W"], False)
            c.set(ox, 15 + by, P["W"], False)
            c.set(ox + 1, 16 + by, P["W"], False)
            c.set(ox, 16 + by, P["E"], False)
    elif eyes == "perk":
        c.rect(16, 14 + by, 2, 3, P["E"], False); c.set(16, 14 + by, P["W"], False)
        c.rect(25, 14 + by, 2, 3, P["E"], False); c.set(25, 14 + by, P["W"], False)
    elif eyes == "sleepy":
        c.rect(16, 15 + by, 3, 1, P["E"], False)
        c.rect(25, 15 + by, 3, 1, P["E"], False)
        c.set(16, 16 + by, P["C"], False); c.set(25, 16 + by, P["C"], False)
    elif eyes == "left":
        c.rect(15, 15 + by, 2, 2, P["E"], False); c.set(15, 15 + by, P["W"], False)
        c.rect(24, 15 + by, 2, 2, P["E"], False); c.set(24, 15 + by, P["W"], False)
    elif eyes == "right":
        c.rect(17, 15 + by, 2, 2, P["E"], False); c.set(17, 15 + by, P["W"], False)
        c.rect(26, 15 + by, 2, 2, P["E"], False); c.set(26, 15 + by, P["W"], False)

    c = add_outline(c, P["O"])

    # Optional tossed / chewed bone treat (follows Pip's head bob)
    if bone_pos is not None:
        bx, by_bone = bone_pos
        by_bone += by
        bone_grid = (
            [".OO...OO.", "OTTO.OTTO", "OTTTTTTTO", "OUUUUUUUO", "OTTO.OTTO", ".OO...OO."]
            if bone_size == "full" else
            [".OO.OO.", "OTTTTTO", "OUUUUUO", "OTTTTTO", ".OO.OO."]
        )
        c.blit(from_grid(bone_grid, P), bx, by_bone)

    # Mouth & tongue drawn AFTER the bone so Pip's lips clamp it in his mouth
    if mouth == "happy":
        c.rect(20, 21 + by, 3, 1, P["E"], False)
        c.rect(20, 22 + by, 3, 2, P["P"], False); c.set(21, 22 + by, P["Q"], False)
    elif mouth == "pant":
        c.rect(19, 20 + by, 5, 2, P["E"], False)
        c.rect(20, 21 + by, 3, 4, P["P"], False); c.set(21, 21 + by, P["Q"], False); c.set(21, 22 + by, P["Q"], False)
        c.rect(20, 25 + by, 3, 1, P["P"], False); c.set(21, 25 + by, P["Q"], False)
    elif mouth == "bark":
        c.rect(19, 20 + by, 5, 3, P["E"], False)
        c.rect(20, 21 + by, 3, 2, P["P"], False); c.set(21, 21 + by, P["Q"], False)
    elif mouth == "eat":
        c.rect(19, 21 + by, 5, 1, P["E"], False)       # upper lip clamping the bone
        c.rect(20, 22 + by, 3, 2, P["P"], False)       # tongue over the bone center
        c.set(21, 22 + by, P["Q"], False)
        c.set(19, 22 + by, P["E"], False); c.set(23, 22 + by, P["E"], False)
    elif mouth == "flat":
        c.rect(20, 22 + by, 3, 1, P["E"], False)
    elif mouth == "yawn":
        c.rect(19, 20 + by, 5, 5, P["E"], False)
        c.rect(20, 22 + by, 3, 3, P["P"], False); c.set(21, 23 + by, P["Q"], False)
    elif mouth == "tongue":
        c.rect(19, 21 + by, 5, 1, P["E"], False)
        c.rect(20, 22 + by, 3, 4, P["P"], False); c.set(21, 23 + by, P["Q"], False)
        c.set(21, 25 + by, P["Q"], False)

    # Tiny biscuit crumbs while chewing
    if crumbs:
        for cx, cy in crumbs:
            c.set(cx, cy + by, P["T"], False)

    # Tennis ball clamped in Pip's mouth during fetch
    if prop_pos is not None:
        px, py = prop_pos
        py += by
        ball_grid = (
            [".OOO.", "OYYYO", "OYWYO", "OYYYO", ".OOO."]
            if prop_kind == "ball" else
            [".OO...OO.", "OTTO.OTTO", "OTTTTTTTO", "OUUUUUUUO", "OTTO.OTTO", ".OO...OO."]
        )
        ball_pal = dict(P, Y=hex_c("#C8E64B"), W=hex_c("#F4FFC4")) if prop_kind == "ball" else P
        c.blit(from_grid(ball_grid, ball_pal), px, py)

    # Tiny sweat drop / sneeze puff
    if sweat:
        for dx, dy in ((0, 0), (-1, 1), (0, 1), (1, 1), (0, 2)):
            c.set(36 + dx, 9 + dy + by, hex_c("#7FD4F7"), False)
        c.set(36, 10 + by, hex_c("#FFFFFF"), False)
    if blink_puff:
        for dx, dy in ((0, 0), (1, 0), (-1, 1), (0, 1), (1, 1), (2, 1)):
            c.set(34 + dx, 21 + dy + by, hex_c("#F4FAFF"), False)

    # Ground shadow stays anchored on horizon even when jumping!
    sh_shrink = jump
    _draw_soft_shadow(c, 15 + sh_shrink, 37 - sh_shrink, 44, alpha=max(32, 68 - jump * 14))
    return c


def _flopped_pip(kick=0, playdead=False):
    """Pip flopped on his back/side for belly rubs or dramatic play-dead."""
    c = Canvas(52, 48)
    P = PIP_PALETTE

    def curly_blob(cx, cy, rx, ry, seed=1):
        for y in range(int(math.floor(cy - ry)) - 1, int(math.ceil(cy + ry)) + 2):
            for x in range(int(math.floor(cx - rx)) - 1, int(math.ceil(cx + rx)) + 2):
                dx, dy = (x - cx) / rx, (y - cy) / ry
                wob = 0.06 * math.sin(math.atan2(dy, dx) * 6 + seed)
                if dx * dx + dy * dy <= (1.0 + wob) ** 2:
                    c.set(x, y, P["B"], False)
        rng = random.Random(seed)
        for _ in range(max(4, int((rx * ry) * 0.28))):
            ang = rng.uniform(0, math.tau)
            dist = rng.uniform(0.15, 0.78)
            tx = int(round(cx + math.cos(ang) * rx * dist))
            ty = int(round(cy + math.sin(ang) * ry * dist))
            col = P["L"] if ty < cy - ry * 0.30 else P["C"]
            c.set(tx, ty, col, False)
            if rng.random() > 0.35:
                c.set(tx + 1, ty, col, False)

    # Curled tail on the right
    curly_blob(41.0, 37.0, 3.0, 2.8, seed=81)
    curly_blob(43.0, 34.0, 2.2, 2.2, seed=82)
    # Belly-up torso
    curly_blob(29.5, 36.5, 11.0, 6.2, seed=83)
    # Red-and-black mesh harness across the exposed belly
    for x in range(23, 35):
        c.set(x, 33, P["R"] if (x % 2 == 0) else P["D"], False)
        c.set(x, 34, P["G"] if (x % 2 == 0) else P["H"], False)
    for y in range(33, 39):
        c.set(27, y, P["R"] if (y % 2 == 0) else P["D"], False)
        c.set(32, y, P["R"] if (y % 2 == 0) else P["D"], False)
    c.set(29, 35, P["A"], False); c.set(30, 35, P["A"], False)

    # Four paws in the air; one back leg kicks in a 3-frame loop
    kick_dx = (-2, 0, 2)[kick % 3]
    curly_blob(23.0 + kick_dx, 28.0, 2.5, 4.0, seed=84)
    curly_blob(30.0 - kick_dx // 2, 27.5, 2.4, 3.8, seed=85)
    c.set(23 + kick_dx, 24, P["C"], False)
    c.set(30 - kick_dx // 2, 24, P["C"], False)
    curly_blob(36.0, 30.0, 2.6, 3.4, seed=86)
    curly_blob(40.0, 31.0, 2.4, 3.0, seed=87)

    # Floppy ears splayed + curly head on the left
    curly_blob(9.0, 27.0, 4.0, 5.2, seed=88)
    curly_blob(17.5, 26.5, 3.9, 5.0, seed=89)
    curly_blob(13.5, 32.0, 7.4, 6.4, seed=90)
    curly_blob(11.0, 26.8, 3.8, 2.8, seed=91)
    curly_blob(16.5, 26.6, 3.8, 2.8, seed=92)

    # Warm brown muzzle + glossy nose
    for y in range(31, 37):
        for x in range(9, 19):
            if ((x - 13.5) / 4.4) ** 2 + ((y - 33.5) / 3.1) ** 2 <= 1.0:
                c.set(x, y, P["N"] if y == 32 and x in (11, 12, 15, 16) else P["M"], False)
    c.rect(12, 30, 3, 2, P["E"], False); c.set(12, 30, P["L"], False)

    # Happy closed eyes (belly rub) or X / squint eyes (play dead)
    if playdead:
        for ox in (9, 18):
            c.set(ox - 1, 29, P["W"], False); c.set(ox + 1, 29, P["W"], False)
            c.set(ox, 30, P["W"], False)
            c.set(ox - 1, 31, P["W"], False); c.set(ox + 1, 31, P["W"], False)
    else:
        for ox in (9, 18):
            c.set(ox - 1, 30, P["W"], False)
            c.set(ox, 29, P["W"], False)
            c.set(ox + 1, 30, P["W"], False)
            c.set(ox, 30, P["E"], False)

    c = add_outline(c, P["O"])
    # Tongue-out smile (belly rub) or limp tongue (play dead)
    c.rect(12, 36, 3, 2, P["E"], False)
    c.rect(12, 37, 3, 4 if playdead else 2, P["P"], False)
    c.set(13, 37, P["Q"], False)
    if playdead:
        # Tiny blue sweat-drop near the forehead
        for dx, dy in ((0, 0), (-1, 1), (0, 1), (1, 1), (0, 2)):
            c.set(21 + dx, 24 + dy, hex_c("#7FD4F7"), False)
        c.set(21, 25, hex_c("#FFFFFF"), False)
    _draw_soft_shadow(c, 8, 45, 43, alpha=68)
    return c


def _stretch_pip(frame=0):
    """3-frame morning big stretch & yawn before settling into daytime idle."""
    if frame == 0:
        # Play-bow: front legs stretched out forward, head low, big yawn
        c = _base_pip("up", "happy", "yawn", "normal", body_bob=2, jump=0)
        P = PIP_PALETTE
        c.rect(8, 41, 8, 2, P["B"], False)
        c.rect(7, 41, 1, 2, P["O"], False)
        c.set(10, 40, P["C"], False)
        return c
    if frame == 1:
        # Big upward stretch with raised paws
        return _base_pip("bigwag", "happy", "yawn", "lifted", body_bob=-2, jump=2, wave_paw=True)
    # Frame 2: settling back down with a content blink
    return _base_pip("wag", "blink", "happy", "normal", body_bob=0, jump=0)


def make_sleeping_pip(breath=0):
    c = Canvas(52, 48)
    P = PIP_PALETTE

    def curly_blob(cx, cy, rx, ry, seed=1):
        for y in range(int(math.floor(cy - ry)) - 1, int(math.ceil(cy + ry)) + 2):
            for x in range(int(math.floor(cx - rx)) - 1, int(math.ceil(cx + rx)) + 2):
                dx, dy = (x - cx) / rx, (y - cy) / ry
                wob = 0.06 * math.sin(math.atan2(dy, dx) * 6 + seed)
                if dx * dx + dy * dy <= (1.0 + wob) ** 2:
                    c.set(x, y, P["B"], False)
        rng = random.Random(seed)
        for _ in range(max(4, int((rx * ry) * 0.28))):
            ang = rng.uniform(0, math.tau)
            dist = rng.uniform(0.15, 0.78)
            tx = int(round(cx + math.cos(ang) * rx * dist))
            ty = int(round(cy + math.sin(ang) * ry * dist))
            col = P["L"] if ty < cy - ry * 0.30 else P["C"]
            c.set(tx, ty, col, False)
            if rng.random() > 0.35:
                c.set(tx + 1, ty, col, False)

    curly_blob(28.5, 35.0 - breath, 12.2, 6.8 + breath * 0.4, seed=71)
    curly_blob(39.8, 36.5, 3.6, 3.2, seed=72)
    curly_blob(41.8, 33.5, 2.5, 2.4, seed=73)
    for dy in range(7):
        x = 24 + dy // 2
        c.set(x, 29 + dy - breath, P["R"], False)
        c.set(x + 1, 29 + dy - breath, P["D"], False)
    c.rect(25, 34 - breath, 5, 3, P["H"], False)
    c.set(26, 35 - breath, P["G"], False); c.set(28, 35 - breath, P["G"], False); c.set(27, 34 - breath, P["A"], False)
    curly_blob(16, 40.2, 3.8, 2.0, seed=74)
    curly_blob(22, 40.5, 3.3, 1.9, seed=75)
    curly_blob(16.5, 32.5, 7.6, 6.4, seed=76)
    curly_blob(10.5, 35.5, 3.4, 4.6, seed=77)
    curly_blob(23.5, 35.0, 3.4, 4.2, seed=78)
    for y in range(34, 39):
        for x in range(13, 20):
            if (x - 16.5) ** 2 / 11 + (y - 36.5) ** 2 / 6 <= 1.0:
                c.set(x, y, P["M"], False)
    c.rect(14, 35, 3, 2, P["E"], False); c.set(14, 35, P["L"], False)
    c.set(16, 32, P["W"], False); c.set(17, 33, P["W"], False); c.set(18, 33, P["W"], False); c.set(19, 32, P["W"], False)
    c = add_outline(c, P["O"])
    _draw_soft_shadow(c, 10, 44, 43, alpha=68)
    return c


def make_aod_pip():
    src = make_sleeping_pip(0)
    out = Canvas(src.w, src.h)
    for y in range(src.h):
        for x in range(src.w):
            p = src.get(x, y)
            if p[3] == 0 or y >= 43:
                continue
            is_edge = any(src.get(x + dx, y + dy)[3] == 0 for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
            if is_edge:
                out.set(x, y, hex_c("#8E96A4"), False)
            elif p == (255, 255, 255, 255):
                out.set(x, y, hex_c("#B8C0CC"), False)
            elif (x + y) % 5 == 0 and y < 38:
                out.set(x, y, hex_c("#1E2128"), False)
    return out


def _draw_sparkle(canvas, sx, sy):
    canvas.set(sx, sy, hex_c("#FFFFFF"), False)
    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        canvas.set(sx + dx, sy + dy, hex_c("#FFE169"), False)


def generate_pip_sprites():
    # Idle (4 frames): breathing bounce + wagging curly tail + blink!
    idle_cfg = [
        ("up", "open", "happy", 0),
        ("wag", "open", "happy", -1),
        ("left", "open", "happy", 0),
        ("up", "blink", "happy", 0),
    ]
    for i, (t, e, m, b) in enumerate(idle_cfg):
        _base_pip(t, e, m, "normal", b).scale_nearest(3).save_png(os.path.join(SPRITES_DIR, f"pip_idle_{i}.png"))

    # Poke / Tap (4 frames): ears perk up, joyful jump, happy bark!
    poke_cfg = [
        ("up", "perk", "happy", 0, 0),
        ("bigwag", "perk", "bark", -1, 2),
        ("wag", "happy", "bark", -1, 3),
        ("bigwag", "happy", "happy", 0, 1),
    ]
    for i, (t, e, m, b, j) in enumerate(poke_cfg):
        sp = _base_pip(t, e, m, "lifted", b, jump=j)
        if i in (1, 2):
            _draw_sparkle(sp, 7, 8)
            _draw_sparkle(sp, 41, 10)
        sp.scale_nearest(3).save_png(os.path.join(SPRITES_DIR, f"pip_poke_{i}.png"))

    # Feed (10 smooth frames): bone arcs from the ground into Pip's mouth, gets
    # clamped between his lips, chewed with crumbs, then gulped happily!
    eat_cfg = [
        # tail,     eyes,    mouth,   bob, bone_pos,  size,  crumbs
        ("up",     "perk",  "happy",  0, (9, 33),   "full", None),
        ("up",     "perk",  "happy",  0, (11, 29),  "full", None),
        ("wag",    "perk",  "bark",  -1, (13, 25),  "full", None),
        ("wag",    "happy", "bark",  -1, (15, 22),  "full", None),
        ("bigwag", "happy", "eat",    0, (17, 20),  "full", None),
        ("wag",    "happy", "eat",    1, (17, 20),  "full", [(14, 24), (27, 23)]),
        ("bigwag", "happy", "eat",    0, (17, 20),  "full", [(15, 26), (27, 22)]),
        ("wag",    "happy", "eat",    1, (18, 21),  "mini", [(15, 23), (26, 25)]),
        ("bigwag", "happy", "eat",    0, (18, 21),  "mini", [(15, 25), (26, 22)]),
        ("bigwag", "happy", "happy",  0, None,      None,   [(16, 24)]),
    ]
    for i, (t, e, m, b, bp, size, crumbs) in enumerate(eat_cfg):
        sp = _base_pip(t, e, m, "normal", b, bone_pos=bp, bone_size=size or "full", crumbs=crumbs).scale_nearest(3)
        if i == 0:
            _draw_sparkle(sp, 27, 99)  # new treat flying in from the meadow
        sp.save_png(os.path.join(SPRITES_DIR, f"pip_eat_{i}.png"))

    # High HR >= 110 BPM (3 frames): excited panting bounce + sparkles!
    exc_cfg = [
        ("wag", 0, [(7, 9), (41, 10)]),
        ("bigwag", -1, [(8, 12), (43, 8), (6, 22)]),
        ("left", 0, [(6, 15), (42, 13)]),
    ]
    for i, (t, b, pts) in enumerate(exc_cfg):
        sp = _base_pip(t, "happy", "pant", "lifted", b, jump=1 if i == 1 else 0)
        for sx, sy in pts:
            _draw_sparkle(sp, sx, sy)
        sp.scale_nearest(3).save_png(os.path.join(SPRITES_DIR, f"pip_excited_{i}.png"))

    # Sleep (2 breathing frames)
    make_sleeping_pip(0).scale_nearest(3).save_png(os.path.join(SPRITES_DIR, "pip_sleep_0.png"))
    make_sleeping_pip(1).scale_nearest(3).save_png(os.path.join(SPRITES_DIR, "pip_sleep_1.png"))

    # AOD static outline
    make_aod_pip().scale_nearest(3).save_png(os.path.join(SPRITES_DIR, "pip_aod.png"))

    # Fetch (6 frames): crouch, dash/hop, leap to grab tennis ball, trot home!
    fetch_cfg = [
        ("up",     "perk",  "happy", 0, 1, None),
        ("wag",    "right", "happy", -1, 3, None),
        ("bigwag", "right", "bark",  -1, 4, None),
        ("bigwag", "happy", "eat",    0, 1, (17, 20)),
        ("wag",    "happy", "eat",   -1, 2, (17, 20)),
        ("bigwag", "happy", "happy",  0, 0, None),
    ]
    for i, (t, e, m, b, j, bp) in enumerate(fetch_cfg):
        sp = _base_pip(t, e, m, "lifted" if i in (2, 3) else "normal", b, jump=j,
                       prop_pos=bp, prop_kind="ball")
        if i == 3:
            _draw_sparkle(sp, 8, 12)
            _draw_sparkle(sp, 44, 14)
        sp.scale_nearest(3).save_png(os.path.join(SPRITES_DIR, f"pip_fetch_{i}.png"))

    # Belly Rub / Petting (4-frame kicking leg loop)
    for i in range(4):
        sp = _flopped_pip(kick=i % 3, playdead=False)
        if i == 0:
            _draw_sparkle(sp, 35, 15)
        sp.scale_nearest(3).save_png(os.path.join(SPRITES_DIR, f"pip_belly_{i}.png"))

    # Trick / Spin & Paw Wave (4 frames)
    trick_cfg = [
        ("up",     "perk",  "happy",  0, 0, False, 0),
        ("wag",    "happy", "happy", -1, 2, True,  1),
        ("bigwag", "happy", "bark",  -1, 3, False, -1),
        ("bigwag", "happy", "happy",  0, 1, True,  0),
    ]
    for i, (t, e, m, b, j, wave, tilt) in enumerate(trick_cfg):
        sp = _base_pip(t, e, m, "lifted", b, jump=j, wave_paw=wave, tilt=tilt)
        _draw_sparkle(sp, 7, 9 + i)
        _draw_sparkle(sp, 42, 11 - i)
        sp.scale_nearest(3).save_png(os.path.join(SPRITES_DIR, f"pip_trick_{i}.png"))

    # Play Dead / Nap on Demand (dramatic flop + sweat drop + limp twitch)
    for i in range(4):
        if i < 3:
            sp = _flopped_pip(kick=0 if i == 0 else (i % 2), playdead=True)
            if i == 0:
                _draw_sparkle(sp, 34, 10)
        else:
            sp = _base_pip("bigwag", "perk", "happy", "lifted", 0, jump=2)
        sp.scale_nearest(3).save_png(os.path.join(SPRITES_DIR, f"pip_playdead_{i}.png"))

    # Step Goal Celebration (4-frame bouncy joy + sparkles)
    for i in range(4):
        sp = _base_pip("bigwag" if i % 2 == 0 else "wag", "happy",
                       "pant" if i % 2 else "bark", "lifted", -1, jump=1 + (i % 3),
                       wave_paw=(i % 2 == 1))
        _draw_sparkle(sp, 6, 8 + i)
        _draw_sparkle(sp, 43, 10 - (i % 3))
        sp.scale_nearest(3).save_png(os.path.join(SPRITES_DIR, f"pip_celebrate_{i}.png"))

    # Morning Stretch (3-frame yawn + big stretch)
    for i in range(3):
        _stretch_pip(i).scale_nearest(3).save_png(os.path.join(SPRITES_DIR, f"pip_stretch_{i}.png"))

    # Low Battery droopy idle (2 frames)
    for i, (t, b) in enumerate((("down", 1), ("down", 2))):
        _base_pip(t, "sleepy", "flat", "droop", b, 0).scale_nearest(3).save_png(
            os.path.join(SPRITES_DIR, f"pip_droopy_{i}.png")
        )

    # Charging energized idle (3 frames with embedded sparkles)
    for i in range(3):
        sp = _base_pip(("wag", "bigwag", "left")[i], "happy", "pant", "lifted",
                       -1 if i == 1 else 0, jump=1 if i == 1 else 0)
        for sx, sy in ((8, 10 + i), (42, 9 + (2 - i))):
            _draw_sparkle(sp, sx, sy)
        sp.scale_nearest(3).save_png(os.path.join(SPRITES_DIR, f"pip_charge_{i}.png"))

    # Spontaneous idle micro-actions
    _base_pip("up", "perk", "happy", "lifted", 0, 0, tilt=1).scale_nearest(3).save_png(
        os.path.join(SPRITES_DIR, "pip_micro_tilt.png")
    )
    for i in range(2):
        sp = _base_pip("up", "blink" if i else "happy", "happy", "normal", 0, 0,
                       tilt=1 if i == 0 else -1, wave_paw=True)
        sp.scale_nearest(3).save_png(os.path.join(SPRITES_DIR, f"pip_micro_scratch_{i}.png"))
    for i in range(3):
        sp = _base_pip("bigwag", "blink" if i else "perk", "bark" if i == 1 else "happy",
                       "lifted", -1 if i == 1 else 0, jump=1 if i == 1 else 0,
                       blink_puff=(i >= 1), sweat=(i == 2))
        sp.scale_nearest(3).save_png(os.path.join(SPRITES_DIR, f"pip_micro_sneeze_{i}.png"))
    _base_pip("wag", "happy", "happy", "lifted", -1, 2).scale_nearest(3).save_png(
        os.path.join(SPRITES_DIR, "pip_micro_hop.png")
    )
    _base_pip("up", "left", "happy", "normal", 0, 0).scale_nearest(3).save_png(
        os.path.join(SPRITES_DIR, "pip_look_left.png")
    )
    _base_pip("up", "right", "happy", "normal", 0, 0).scale_nearest(3).save_png(
        os.path.join(SPRITES_DIR, "pip_look_right.png")
    )


# ---------------------------------------------------------------------------
# 4. Holiday Props, Dream Bubbles, Eid Sheep, Reactions, Scene Icons
# ---------------------------------------------------------------------------

def generate_overlays():
    # Santa hat (72x36)
    santa = [
        "...........OOOOO........",
        ".........OORRRRROO......",
        "........ORRRRRRRRROO....",
        ".......ORRRSSSSRRRROO...",
        "......ORRRRRRRRRRRRROO..",
        ".....ORRRRRRRRRRROWWWO..",
        "....ORRRDDDDRRRROWWWWWO.",
        "...OOOOOOOOOOOOOOWWWWWO.",
        "..OWWWWWWWWWWWWWWOWWWOO.",
        ".OWWWWWWWWWWWWWWWOOOO...",
        ".OWWWCCCCCCCCCWWWO......",
        "..OOOOOOOOOOOOOOO.......",
    ]
    from_grid(santa, {
        ".": TRANSPARENT, "O": hex_c("#141418"), "R": hex_c("#D93832"),
        "S": hex_c("#F25C54"), "D": hex_c("#A8231E"), "W": hex_c("#FFFFFF"), "C": hex_c("#DDE6F0"),
    }).scale_nearest(3).save_png(os.path.join(SPRITES_DIR, "hat_santa.png"))

    # Birthday Party hat (45x39)
    party = [
        "......OYO......", ".....OYYYO.....", "......OYO......", ".....OOBOO.....",
        "....OBPPPBO....", "....OBBBYBO....", "...OBYYYYYBO...", "...OBBPPPBBO...",
        "..OBPPPPPPPBO..", "..OBBYYYYYBBO..", ".OBYYYYYYYYYBO.", ".OBBPPPPPPPBBO.",
        ".OOOOOOOOOOOOO.",
    ]
    from_grid(party, {
        ".": TRANSPARENT, "O": hex_c("#181820"), "Y": hex_c("#FFD94A"),
        "B": hex_c("#4CC9F0"), "P": hex_c("#F72585"),
    }).scale_nearest(3).save_png(os.path.join(SPRITES_DIR, "hat_party.png"))

    # Witch hat for Halloween (72x42).
    witch = Canvas(24, 14)
    for y in range(1, 10):
        left = 20 - y
        right = 20 + y // 2
        for x in range(left, right + 1):
            edge = x == left or x == right or y == 9
            witch.set(x, y, hex_c("#241B31" if edge else "#7144A5"), False)
    witch.rect(3, 10, 21, 2, hex_c("#241B31"), False)
    witch.rect(4, 10, 19, 1, hex_c("#FFD94A"), False)
    witch.rect(15, 8, 4, 2, hex_c("#FFD94A"), False)
    witch.scale_nearest(3).save_png(os.path.join(SPRITES_DIR, "hat_witch.png"))

    # Paper plane for office moments (48x30), with a subtly shifted second frame.
    for f in (0, 1):
        plane = Canvas(24, 15)
        shift = f
        for x in range(2, 23):
            upper = max(1, 11 - int((x - 2) * 0.48) + shift)
            lower = min(13, 11 + int((x - 2) * 0.12) + shift)
            plane.set(x, upper, hex_c("#34465C"))
            plane.set(x, lower, hex_c("#34465C"))
        for x in range(3, 20):
            upper = max(2, 10 - int((x - 3) * 0.43) + shift)
            lower = min(12, 10 + int((x - 3) * 0.10) + shift)
            for y in range(upper + 1, lower):
                plane.set(x, y, hex_c("#F8F5E9" if y < 10 else "#D9E1E8"))
        for x in range(3, 17):
            y = 11 + int((x - 3) * 0.12) + shift
            plane.set(x, y, hex_c("#34465C"))
        plane.scale_nearest(2).save_png(os.path.join(SPRITES_DIR, f"paper_plane_{f}.png"))

    # Small scene decorations used by the holiday renderer.
    ornaments = {
        "holiday_heart": (
            (12, 12),
            ["..OO....OO..", ".OWWO..OWWO.", "OWWWWOWWWWWO",
             "OWWWWWWWWWWO", ".OWWWWWWWWO.", "..OWWWWWO...",
             "...OWWWO....", "....OWO.....", ".....O......"],
            {".": TRANSPARENT, "O": hex_c("#9D2637"), "W": hex_c("#F56A79")},
            2,
        ),
        "holiday_bat": (
            (14, 10),
            ["O............O", "OOO........OOO", ".OOOO....OOOO.",
             "..OOOO..OOOO..", "...OOOOOOOO...", "....OWOOOOO...", 
             "...OOOWWWOOO...", "...O.O...O.O..", "..O.........O.", ".O...........O"],
            {".": TRANSPARENT, "O": hex_c("#242033"), "W": hex_c("#D7D0EA")},
            3,
        ),
        "holiday_pumpkin": (
            (14, 12),
            ["......OO......", "....OOOOOO....", "..OOYYYYYYOO..",
             ".OYYYYYYYYYYO.", "OYYYYYYYYYYYYO", "OYYOYYYYYYOYYO",
             "OYYYYYYYYYYYYO", ".OYYYYYYYYYYO.", "..OOYYYYYYOO..",
             "....OOOOOO....", "......OO......", "......OO......"],
            {".": TRANSPARENT, "O": hex_c("#9C4A25"), "Y": hex_c("#F28C28")},
            3,
        ),
        "holiday_flag": (
            (16, 10),
            ["OO..............", "OO..............", "OORRRRRRRRRRRRR.",
             "OORRRRRRRRRRRRR.", "OOWWWWWWGWWWWWW.", "OOWWWWWWGWWWWWW.",
             "OOBBBBBBBBBBBBB.", "OOBBBBBBBBBBBBB.", "OO..............",
             "OO.............."],
            {".": TRANSPARENT, "O": hex_c("#25212C"), "W": hex_c("#FFFFFF"),
             "R": hex_c("#D43B3B"), "B": hex_c("#22212A"), "G": hex_c("#D8AD4A")},
            3,
        ),
        "holiday_bouquet": (
            (14, 20),
            ["....R....Y....", "...RWR..YBY...", "....R....Y....",
             "......GG......", "...P..GG..P...", "..PP..GG..PP..",
             "...P..GG..P...", "......GG......", ".....G.G......",
             ".....G.G......", ".....G.G......", ".....G.G......",
             ".....G.G......", ".....G.G......", "....GG.GG.....",
             ".....GG.......", ".....GG.......", "....GGGGG......",
             "...GG...GG.....", "..GG.....GG...."],
            {".": TRANSPARENT, "R": hex_c("#E04B62"), "W": hex_c("#FFE7E7"),
             "Y": hex_c("#FFD94A"), "B": hex_c("#77BCE8"), "P": hex_c("#B66BC4"),
             "G": hex_c("#3D8A50")},
            3,
        ),
        "holiday_onion": (
            (10, 14),
            ["....GG....", "...GGGG...", "..G.GGG...", "...GG.GG..",
             "....G.GG..", ".....G....", "....GG....", "...GWWG...",
             "..DWWWWD..", ".DWWWWWWD.", ".DWWWWWWD.", "..DWWWWD..",
             "...BWWB...", "....BB...."],
            {".": TRANSPARENT, "G": hex_c("#3F8B45"), "W": hex_c("#F4F0D8"),
             "D": hex_c("#6C5037"), "B": hex_c("#8A5A3D")},
            3,
        ),
    }
    for name, (size, grid, palette, scale) in ornaments.items():
        tile = Canvas(size[0], size[1])
        sprite = from_grid(grid, palette)
        tile.blit(sprite, (size[0] - sprite.w) // 2, (size[1] - sprite.h) // 2)
        tile.scale_nearest(scale).save_png(os.path.join(SPRITES_DIR, f"{name}.png"))

    eggs = Canvas(24, 16)
    egg_colors = [
        (5, 7, 3, 5, "#D94F83", "#7C315F"),
        (12, 6, 3, 5, "#46B7D2", "#285A79"),
        (19, 7, 3, 5, "#F2C14E", "#8E5C2C"),
    ]
    for cx, cy, rx, ry, fill, outline in egg_colors:
        eggs.ellipse(cx, cy, rx, ry, hex_c(outline))
        eggs.ellipse(cx, cy, rx - 1, ry - 1, hex_c(fill))
    eggs.rect(3, 6, 5, 1, hex_c("#FFE7A3"))
    eggs.rect(4, 9, 3, 1, hex_c("#F5A6C2"))
    for x in (11, 13):
        eggs.set(x, 4, hex_c("#FFE7A3"))
        eggs.set(x, 8, hex_c("#FFE7A3"))
        eggs.set(x, 10, hex_c("#FFE7A3"))
    eggs.rect(17, 6, 5, 1, hex_c("#52A675"))
    eggs.set(18, 9, hex_c("#FFF0A6"))
    eggs.set(20, 9, hex_c("#FFF0A6"))
    eggs.rect(1, 13, 22, 2, hex_c("#79502F"))
    eggs.rect(3, 13, 18, 1, hex_c("#C18A4A"))
    for x in range(2, 23, 4):
        eggs.set(x, 14, hex_c("#E7B767"))
    eggs.scale_nearest(2).save_png(os.path.join(SPRITES_DIR, "holiday_eggs_office.png"))
    eggs.scale_nearest(3).save_png(os.path.join(SPRITES_DIR, "holiday_eggs.png"))

    gift = Canvas(30, 24)
    gift_ink = hex_c("#74344F")
    gift.rect(5, 9, 20, 13, gift_ink)
    gift.rect(6, 10, 18, 11, hex_c("#E75578"))
    gift.rect(4, 7, 22, 3, gift_ink)
    gift.rect(5, 8, 20, 2, hex_c("#FF91A9"))
    gift.rect(14, 8, 3, 14, hex_c("#FFD166"))
    gift.rect(5, 13, 20, 2, hex_c("#FFD166"))
    gift.ellipse(11, 6, 4, 3, hex_c("#B8325A"))
    gift.ellipse(19, 6, 4, 3, hex_c("#B8325A"))
    gift.ellipse(11, 5, 3, 2, hex_c("#FF91A9"))
    gift.ellipse(19, 5, 3, 2, hex_c("#FF91A9"))
    gift.circle(15, 7, 2, hex_c("#FFD166"))
    gift.scale_nearest(2).save_png(os.path.join(SPRITES_DIR, "holiday_valentine_gift.png"))

    small_gift = Canvas(21, 18)
    small_gift.rect(4, 7, 13, 10, gift_ink)
    small_gift.rect(5, 8, 11, 8, hex_c("#E75578"))
    small_gift.rect(3, 5, 15, 3, gift_ink)
    small_gift.rect(4, 6, 13, 2, hex_c("#FF91A9"))
    small_gift.rect(10, 6, 2, 11, hex_c("#FFD166"))
    small_gift.rect(4, 11, 13, 2, hex_c("#FFD166"))
    small_gift.ellipse(8, 4, 3, 2, hex_c("#B8325A"))
    small_gift.ellipse(13, 4, 3, 2, hex_c("#B8325A"))
    small_gift.circle(10, 5, 1, hex_c("#FFD166"))
    small_gift.scale_nearest(2).save_png(os.path.join(SPRITES_DIR, "holiday_valentine_gift_office.png"))

    iftar = Canvas(24, 12)
    iftar.ellipse(10, 8, 10, 3, hex_c("#6C4936"))
    iftar.ellipse(10, 7, 9, 2, hex_c("#D4A15F"))
    iftar.ellipse(10, 7, 7, 1, hex_c("#F5E7C6"))
    for x, y in ((5, 6), (7, 5), (9, 6), (11, 5), (13, 6), (15, 5)):
        iftar.ellipse(x, y, 1, 1, hex_c("#743B2D"))
        iftar.set(x, y - 1, hex_c("#B75C3E"))
    iftar.rect(19, 3, 4, 1, hex_c("#6C4936"))
    iftar.rect(20, 4, 3, 5, hex_c("#6DAFC0"))
    iftar.rect(19, 9, 5, 1, hex_c("#D4A15F"))
    iftar.set(20, 4, hex_c("#E9F6E7"))
    iftar.scale_nearest(2).save_png(os.path.join(SPRITES_DIR, "holiday_ramadan_table.png"))

    # Christmas tree (2-frame twinkling lights, 84x114)
    for f in (0, 1):
        tree = Canvas(28, 38)
        g1, g2, g3 = hex_c("#2D8A4E"), hex_c("#1E6B3A"), hex_c("#40A863")
        for dx, dy in ((0, 0), (-1, 0), (1, 0), (0, -1), (0, 1), (0, -2), (-2, 0), (2, 0)):
            tree.set(13 + dx, 4 + dy, hex_c("#FFF8C9" if f == 1 else "#FFE156"))
        for y0, y1, w0, w1 in ((6, 13, 4, 8), (13, 21, 6, 11), (20, 30, 8, 13)):
            for y in range(y0, y1):
                hw = int(round(w0 + (w1 - w0) * (y - y0) / max(1, y1 - y0 - 1)))
                for x in range(13 - hw, 14 + hw):
                    col = g3 if (y == y0 or (x + y) % 5 == 0) else (g2 if x > 15 or y == y1 - 1 else g1)
                    tree.set(x, y, col)
        tree.rect(11, 30, 5, 6, hex_c("#6E472B"))
        orns = [(11, 10, "#E63946"), (16, 12, "#FFD166"), (9, 17, "#4CC9F0"), (14, 18, "#E63946"),
                (19, 19, "#F77F00"), (8, 25, "#FFD166"), (13, 24, "#4CC9F0"), (18, 26, "#E63946"), (21, 28, "#FFD166")]
        for idx, (ox, oy, oc) in enumerate(orns):
            tree.rect(ox, oy, 2, 2, hex_c(oc))
            if (idx + f) % 2 == 0:
                tree.set(ox, oy, hex_c("#FFFFFF"))
        for sx, sy in ((8, 12), (18, 12), (6, 20), (21, 20), (4, 29), (23, 29)):
            tree.rect(sx, sy, 2, 1, hex_c("#FFFFFF"))
        add_outline(tree, hex_c("#14241B")).scale_nearest(3).save_png(os.path.join(SPRITES_DIR, f"holiday_tree_{f}.png"))

    # Ramadan Fanous Lantern (2-frame glowing pulse, 44x84)
    for f in (0, 1):
        lan = Canvas(22, 42)
        gold, gold_hi, gold_sh = hex_c("#E8B93B"), hex_c("#FFE17D"), hex_c("#A67C1D")
        for y in range(0, 10):
            lan.set(11, y, gold_sh if y % 2 else gold)
        lan.circle(11, 24, 9.5 + (1.0 if f else 0.0), (255, 212, 90, 95 if f else 65))
        lan.rect(9, 10, 5, 2, gold); lan.rect(7, 12, 9, 2, gold_hi); lan.rect(6, 14, 11, 2, gold_sh)
        lan.rect(6, 16, 11, 14, hex_c("#FFD966" if f else "#FFCA4B"))
        lan.rect(8, 17, 7, 12, hex_c("#FFF8CC" if f else "#FFF2B0"))
        for x in (6, 11, 16):
            lan.rect(x, 16, 1, 14, gold_sh)
        lan.rect(5, 16, 1, 14, gold); lan.rect(17, 16, 1, 14, gold)
        lan.rect(8, 21, 2, 4, hex_c("#E05A47")); lan.rect(13, 21, 2, 4, hex_c("#2A9D8F"))
        lan.rect(5, 30, 13, 2, gold); lan.rect(7, 32, 9, 2, gold_hi); lan.rect(8, 34, 7, 2, gold_sh)
        lan.scale_nearest(2).save_png(os.path.join(SPRITES_DIR, f"holiday_ramadan_{f}.png"))

    # Eid Festive Bunting Banner (2-frame sparkling garlands, 240x36)
    for f in (0, 1):
        bn = Canvas(120, 18)
        rope = hex_c("#3B3228")
        cols = [hex_c("#2A9D8F"), hex_c("#E9C46A"), hex_c("#E76F51"), hex_c("#4CC9F0")]
        for x in range(120):
            ry = 2 + int(round(math.sin(x * math.pi / 119.0) * 6))
            bn.set(x, ry, rope)
            if 8 <= x <= 110 and x % 14 == 6:
                pcol = cols[((x // 14) + f) % len(cols)]
                for dy in range(7):
                    hw = max(0, 3 - dy // 2)
                    bn.rect(x - hw, ry + 1 + dy, hw * 2 + 1, 1, pcol)
                if ((x // 14) + f) % 2 == 0:
                    bn.set(x, ry + 3, hex_c("#FFFFFF"))
        bn.scale_nearest(2).save_png(os.path.join(SPRITES_DIR, f"holiday_eid_banner_{f}.png"))

    # Cute wandering pixel sheep for Eid al-Adha (2 walking frames, 54x42)
    for f in (0, 1):
        sh = Canvas(18, 14)
        wool, shade, face, leg = hex_c("#F8F6F0"), hex_c("#DCD7CA"), hex_c("#2D2A2E"), hex_c("#3A353B")
        # Fluffy wool body
        sh.ellipse(9.5, 6.8, 5.2, 3.8, wool)
        sh.ellipse(9.5, 8.2, 4.5, 2.2, shade)
        # Head facing left
        sh.rect(2, 4, 4, 4, face)
        sh.set(3, 5, hex_c("#FFFFFF"))  # tiny eye
        sh.rect(4, 3, 2, 2, wool)  # fluffy bangs
        # Legs alternating step!
        l1 = 10 + (1 if f else 0)
        l2 = 10 + (0 if f else 1)
        sh.rect(6, l1, 1, 3, leg)
        sh.rect(8, l2, 1, 3, leg)
        sh.rect(11, l1, 1, 3, leg)
        sh.rect(13, l2, 1, 3, leg)
        add_outline(sh, hex_c("#1E1E22")).scale_nearest(3).save_png(os.path.join(SPRITES_DIR, f"eid_sheep_{f}.png"))

    # Dreaming thought bubbles (sleeping night state, 56x48)
    for kind in ("bone", "sheep"):
        db = Canvas(28, 24)
        # Thought puffs
        db.circle(4, 21, 1.5, hex_c("#FFFFFF"))
        db.circle(8, 17, 2.2, hex_c("#FFFFFF"))
        db.ellipse(16, 9, 10, 7.5, hex_c("#FFFFFF"))
        # Soft outline
        db = add_outline(db, hex_c("#233349"))
        if kind == "bone":
            bn = from_grid([".OO...OO.", "OTTO.OTTO", "OTTTTTTTO", "OUUUUUUUO", "OTTO.OTTO", ".OO...OO."], PIP_PALETTE)
            db.blit(bn, 11, 6)
        else:
            db.ellipse(16.5, 9.5, 4, 2.8, hex_c("#E8E4DA"))
            db.rect(11, 8, 3, 3, hex_c("#2D2A2E"))
            db.rect(14, 12, 1, 2, hex_c("#2D2A2E"))
            db.rect(18, 12, 1, 2, hex_c("#2D2A2E"))
        db.scale_nearest(2).save_png(os.path.join(SPRITES_DIR, f"dream_{kind}.png"))

    # Treat bone (42x18), Heart bubble (45x33), Woof bubble (66x30), Zzz (36x44)
    from_grid([
        "..OO......OO..", ".OTTOOOOOOTTO.", "OTTTTTTTTTTTTO",
        "OTTTUUUUUUUTTO", ".OTTOOOOOOTTO.", "..OO......OO..",
    ], {".": TRANSPARENT, "O": hex_c("#2B231B"), "T": hex_c("#FFF9EC"), "U": hex_c("#E2D1B3")}).scale_nearest(3).save_png(
        os.path.join(SPRITES_DIR, "treat_bone.png")
    )

    from_grid([
        "...OOO...OOO...", "..OPPPO.OPPPO..", ".OPQPPPOPPPPPO.", ".OPPPPPPPPPPPO.",
        ".OPPPPPPPPPPPO.", "..OPPPPPPPPPO..", "...OPPPPPPPO...", "....OPPPPPO....",
        ".....OPPPO.....", "......OPO......", ".......O.......",
    ], {".": TRANSPARENT, "O": hex_c("#591826"), "P": hex_c("#EE4266"), "Q": hex_c("#FF99B0")}).scale_nearest(3).save_png(
        os.path.join(SPRITES_DIR, "bubble_heart.png")
    )

    woof = Canvas(33, 15)
    woof.rect(2, 1, 29, 10, hex_c("#FFFFFF")); woof.rect(1, 2, 31, 8, hex_c("#FFFFFF"))
    woof.rect(2, 0, 29, 1, hex_c("#233349")); woof.rect(2, 11, 29, 1, hex_c("#233349"))
    woof.rect(0, 2, 1, 8, hex_c("#233349")); woof.rect(32, 2, 1, 8, hex_c("#233349"))
    for px, py in ((1, 1), (31, 1), (1, 10), (31, 10), (9, 12), (13, 12), (10, 13), (11, 13), (12, 13)):
        woof.set(px, py, hex_c("#233349"))
    woof.rect(10, 11, 3, 2, hex_c("#FFFFFF"))
    draw_tiny_text(woof, 4, 3, "WOOF!", hex_c("#233349"))
    woof.scale_nearest(2).save_png(os.path.join(SPRITES_DIR, "bubble_woof.png"))

    for idx in (0, 1):
        zz = Canvas(18, 22)
        draw_tiny_text(zz, 2, 12 - idx, "Z", hex_c("#9AB6DE"))
        draw_tiny_text(zz, 9, 4 - idx, "Z", hex_c("#DCE8FA"))
        zz.scale_nearest(2).save_png(os.path.join(SPRITES_DIR, f"zzz_{idx}.png"))

    # Discreet scene switcher icons (28x28)
    for name, c1, c2, sym in (
        ("meadow", hex_c("#74C7EE"), hex_c("#69A744"), hex_c("#FFE156")),
        ("beach", hex_c("#3BA3DF"), hex_c("#F5DCA0"), hex_c("#F06D51")),
        ("camp", hex_c("#162745"), hex_c("#213D31"), hex_c("#F79D1E")),
    ):
        ic = Canvas(14, 14)
        ic.circle(6.5, 6.5, 6.2, hex_c("#FFFFFF", 200))
        ic.circle(6.5, 6.5, 5.2, c1)
        for y in range(8, 13):
            for x in range(1, 13):
                if (x - 6.5) ** 2 + (y - 6.5) ** 2 <= 5.0 ** 2:
                    ic.set(x, y, c2)
        ic.rect(5, 4, 3, 3, sym)
        ic.scale_nearest(2).save_png(os.path.join(UI_DIR, f"scene_{name}.png"))

    office = Canvas(14, 14)
    office.circle(6.5, 6.5, 6.2, hex_c("#FFFFFF", 200))
    office.circle(6.5, 6.5, 5.2, hex_c("#F4F3EE"))
    office.rect(2, 9, 10, 2, hex_c("#D6AA75"))
    office.rect(3, 4, 6, 5, hex_c("#292A32"))
    office.rect(4, 5, 4, 3, hex_c("#1F2A3D"))
    office.rect(5, 7, 2, 1, hex_c("#5FE08A"))
    office.rect(5, 9, 2, 2, hex_c("#BFC2C9"))
    office.scale_nearest(2).save_png(os.path.join(UI_DIR, "scene_office.png"))

    # --- New interactive & sensor-driven props (crisp nearest-neighbor) ---
    # Tennis ball (18x18) + bounce squash frame
    ball = from_grid([
        "..OOOO..", ".OYYYYO.", "OYWWYYYO", "OYYWWYYO", "OYYYYYYO", ".OYYYYO.",
        "..OOOO..",
    ], {".": TRANSPARENT, "O": hex_c("#24321A"), "Y": hex_c("#C8E64B"), "W": hex_c("#F4FFC4")})
    ball.scale_nearest(2).save_png(os.path.join(SPRITES_DIR, "tennis_ball.png"))
    ball_scale = ball.resize_bilinear(7, 6).scale_nearest(2)
    ball_scale.save_png(os.path.join(SPRITES_DIR, "tennis_ball_squash.png"))

    # Fluttering 2-frame butterfly (21x18)
    for f in (0, 1):
        bf = Canvas(7, 6)
        wing = hex_c("#FF9EC2") if f == 0 else hex_c("#FFD07A")
        edge = hex_c("#8E3B63")
        bf.set(3, 2, hex_c("#24252B")); bf.set(3, 3, hex_c("#24252B")); bf.set(3, 4, hex_c("#24252B"))
        for dx in range(1, 4):
            bf.set(3 - dx, 1 if f == 0 else 2, wing)
            bf.set(3 + dx, 1 if f == 0 else 2, wing)
        bf.rect(1 if f == 0 else 2, (2 if f == 0 else 3), 2, 2, wing)
        bf.rect(4 if f == 0 else 4, (2 if f == 0 else 3), 2, 2, wing)
        bf.set(1, 1 if f == 0 else 2, edge); bf.set(5, 1 if f == 0 else 2, edge)
        bf.set(3, 1, hex_c("#FFF2A6"))
        add_outline(bf, edge).scale_nearest(3).save_png(os.path.join(SPRITES_DIR, f"butterfly_{f}.png"))

    # Floating mini heart for belly rub (24x16)
    from_grid([
        "...OO..OO...", "..OPPOOPPO..", ".OPQQPPPPPO.",
        ".OPPPPPPPPO.", "..OPPPPPO...", "...OPPPO....", "....OPO.....",
    ], {".": TRANSPARENT, "O": hex_c("#591826"), "P": hex_c("#EE4266"), "Q": hex_c("#FF99B0")}
    ).scale_nearest(2).save_png(os.path.join(SPRITES_DIR, "mini_heart.png"))

    # Low battery tiny icon beside Pip (18x21)
    lb = from_grid([
        ".OOOOOOOO.", "O........O", "O.RRRR...O", "O.RRRR...O", "O........O", "OOOOOOOOOO",
        "..OOOO....",
    ], {".": TRANSPARENT, "O": hex_c("#E04038"), "R": hex_c("#E04038")})
    lb.scale_nearest(2).save_png(os.path.join(SPRITES_DIR, "low_battery_icon.png"))

    # Charging lightning bolt above Pip (15x24)
    bolt = from_grid([
        "...OO..", "..OYYO.", ".OYYYO.", "OYYYYO.", "..OYYO.", "...OYO.",
        "..OYYO.", ".OYYYO.", "..OYYO.", "...OO..",
    ], {".": TRANSPARENT, "O": hex_c("#B87B0E"), "Y": hex_c("#FFE169")})
    bolt.scale_nearest(2).save_png(os.path.join(SPRITES_DIR, "charge_bolt.png"))

    # Weather outfits aligned to Pip's 3x pixel grid
    # Sunglasses (51x18) over Pip's eyes
    sg = Canvas(17, 6)
    sg.rect(0, 1, 17, 2, hex_c("#14151B"), False)
    sg.rect(1, 2, 6, 3, hex_c("#1E2430"), False)
    sg.rect(10, 2, 6, 3, hex_c("#1E2430"), False)
    sg.rect(2, 2, 4, 1, hex_c("#6FD4F5"), False)
    sg.rect(11, 2, 4, 1, hex_c("#6FD4F5"), False)
    sg.set(7, 2, hex_c("#14151B"), False); sg.set(8, 2, hex_c("#14151B"), False)
    add_outline(sg, hex_c("#0A0A0D")).scale_nearest(3).save_png(
        os.path.join(SPRITES_DIR, "outfit_sunglasses.png")
    )

    # Tiny pixel umbrella held beside Pip (54x60)
    umb = Canvas(18, 20)
    wood = hex_c("#6E472B")
    umb.rect(8, 9, 1, 9, wood, False)
    for x in range(8, 11):
        umb.set(x, 18, wood, False)
    umb.set(10, 17, wood, False)
    for y in range(2, 10):
        hw = y - 1
        for x in range(9 - hw, 10 + hw):
            col = hex_c("#F27A72") if (x - 9 + y) % 4 == 0 else hex_c("#D9433B")
            umb.set(x, y, col, False)
    for x in range(1, 18):
        umb.set(x, 10, hex_c("#A82B24"), False)
    umb.set(8, 4, hex_c("#FFFFFF"), False)
    umb.set(9, 3, hex_c("#FFFFFF"), False)
    add_outline(umb, hex_c("#233349")).scale_nearest(3).save_png(
        os.path.join(SPRITES_DIR, "outfit_umbrella.png")
    )

    # Cozy pixel scarf around Pip's neck (51x18)
    sc = Canvas(17, 6)
    sc.rect(1, 1, 15, 4, hex_c("#4CC9F0"), False)
    for x in range(2, 15, 3):
        sc.rect(x, 2, 2, 2, hex_c("#F4EBD9"), False)
    sc.rect(12, 4, 3, 3, hex_c("#3BA3DF"), False)
    add_outline(sc, hex_c("#233349")).scale_nearest(3).save_png(
        os.path.join(SPRITES_DIR, "outfit_scarf.png")
    )

    # Pixel rain streaks (3 frames, 466x360)
    for f in range(3):
        rain = Canvas(466, 360)
        rng = random.Random(900 + f)
        for _ in range(42):
            rx = rng.randrange(20, 446)
            ry = (rng.randrange(0, 340) + f * 96) % 340
            for dy in range(5):
                rain.rect(rx - dy // 2, ry + dy * 3, 2, 3, hex_c("#9AD9F5", 175))
        rain.save_png(os.path.join(SPRITES_DIR, f"rain_{f}.png"))

    # Discreet corner action icons (28x28)
    nap = Canvas(14, 14)
    nap.circle(7, 7, 6, hex_c("#FFFFFF", 210))
    nap.circle(7, 7, 5, hex_c("#1E3357", 235))
    for px, py in ((5, 4), (7, 3), (9, 4), (10, 6), (9, 9), (6, 10), (4, 8)):
        nap.set(px, py, hex_c("#DCE8FA"), False)
    nap.set(9, 5, hex_c("#1E3357"), False); nap.set(10, 6, hex_c("#1E3357"), False)
    nap.scale_nearest(2).save_png(os.path.join(UI_DIR, "nap_icon.png"))

    paw = Canvas(14, 14)
    paw.circle(7, 7, 6, hex_c("#FFFFFF", 210))
    paw.circle(7, 7, 5, hex_c("#D9433B", 235))
    paw.ellipse(7, 9, 3.2, 2.4, hex_c("#FFF9EC"), False)
    for tx, ty in ((3, 5), (6, 3), (9, 3), (11, 6)):
        paw.circle(tx, ty, 1.5, hex_c("#FFF9EC"), False)
    paw.scale_nearest(2).save_png(os.path.join(UI_DIR, "paw_icon.png"))


# ---------------------------------------------------------------------------
# 5. Crisp Pixel Fonts
# ---------------------------------------------------------------------------

FONT_5X5 = {
    "A": [".###.", "#...#", "#####", "#...#", "#...#"], "B": ["####.", "#...#", "####.", "#...#", "####."],
    "C": [".####", "#....", "#....", "#....", ".####"], "D": ["####.", "#...#", "#...#", "#...#", "####."],
    "E": ["#####", "#....", "####.", "#....", "#####"], "F": ["#####", "#....", "####.", "#....", "#...."],
    "G": [".####", "#....", "#..##", "#...#", ".###."], "H": ["#...#", "#...#", "#####", "#...#", "#...#"],
    "I": [".###.", "..#..", "..#..", "..#..", ".###."], "J": ["..###", "...#.", "...#.", "#..#.", ".##.."],
    "K": ["#...#", "#..#.", "###..", "#..#.", "#...#"], "L": ["#....", "#....", "#....", "#....", "#####"],
    "M": ["#...#", "##.##", "#.#.#", "#...#", "#...#"], "N": ["#...#", "##..#", "#.#.#", "#..##", "#...#"],
    "O": [".###.", "#...#", "#...#", "#...#", ".###."], "P": ["####.", "#...#", "####.", "#....", "#...."],
    "Q": [".###.", "#...#", "#.#.#", "#..#.", ".##.#"], "R": ["####.", "#...#", "####.", "#..#.", "#...#"],
    "S": [".####", "#....", ".###.", "....#", "####."], "T": ["#####", "..#..", "..#..", "..#..", "..#.."],
    "U": ["#...#", "#...#", "#...#", "#...#", ".###."], "V": ["#...#", "#...#", "#...#", ".#.#.", "..#.."],
    "W": ["#...#", "#...#", "#.#.#", "##.##", "#...#"], "X": ["#...#", ".#.#.", "..#..", ".#.#.", "#...#"],
    "Y": ["#...#", ".#.#.", "..#..", "..#..", "..#.."], "Z": ["#####", "...#.", "..#..", ".#...", "#####"],
    "0": [".###.", "#..##", "#.#.#", "##..#", ".###."], "1": ["..#..", ".##..", "..#..", "..#..", ".###."],
    "2": [".###.", "#...#", "..##.", ".#...", "#####"], "3": ["####.", "....#", ".###.", "....#", "####."],
    "4": ["#..#.", "#..#.", "#####", "...#.", "...#."], "5": ["#####", "#....", "####.", "....#", "####."],
    "6": [".###.", "#....", "####.", "#...#", ".###."], "7": ["#####", "...#.", "..#..", ".#...", ".#..."],
    "8": [".###.", "#...#", ".###.", "#...#", ".###."], "9": [".###.", "#...#", ".####", "....#", ".###."],
    ":": [".....", "..#..", ".....", "..#..", "....."], "!": ["..#..", "..#..", "..#..", ".....", "..#.."],
    "%": ["##..#", "..#..", ".#...", "#..##", "....."], "•": [".....", "..#..", ".###.", "..#..", "....."],
    "-": [".....", ".....", ".###.", ".....", "....."], " ": [".....", ".....", ".....", ".....", "....."],
}

CLOCK_6X7 = {
    "0": [".####.", "######", "##..##", "##..##", "##..##", "######", ".####."],
    "1": ["..##..", ".###..", "####..", "..##..", "..##..", "######", "######"],
    "2": [".####.", "######", "....##", ".####.", "##....", "######", "######"],
    "3": ["#####.", "######", "....##", ".####.", "....##", "######", "#####."],
    "4": ["##..##", "##..##", "##..##", "######", "######", "....##", "....##"],
    "5": ["######", "######", "##....", "#####.", "....##", "######", "#####."],
    "6": [".####.", "######", "##....", "#####.", "##..##", "######", ".####."],
    "7": ["######", "######", "....##", "...##.", "..##..", "..##..", "..##.."],
    "8": [".####.", "######", "##..##", ".####.", "##..##", "######", ".####."],
    "9": [".####.", "######", "##..##", ".#####", "....##", "######", ".####."],
    ":": ["..", "##", "##", "..", "##", "##", ".."],
}


def draw_tiny_text(canvas, x, y, text, color, scale=1, tracking=1):
    cx = x
    for ch in text.upper():
        for gy, row in enumerate(FONT_5X5.get(ch, FONT_5X5[" "])):
            for gx, bit in enumerate(row):
                if bit == "#":
                    canvas.rect(cx + gx * scale, y + gy * scale, scale, scale, color, True)
        cx += ((3 if ch in (":", "!", "•", "I") else 5) + tracking) * scale
    return cx


def measure_tiny_text(text, scale=1, tracking=1):
    w = 0
    for ch in text.upper():
        w += ((3 if ch in (":", "!", "•", "I") else 5) + tracking) * scale
    return max(0, w - tracking * scale)


# Contextual mood phrases (matching watchface/index.js)
SPEECH_PHRASES = {
    "woof": "Woof!",
    "walk": "Walk?",
    "petme": "Pet me!",
    "treat": "Treat?",
    "zoomies": "Zoomies!",
    "run": "Run!",
    "zzz": "Zzz...",
    "tired": "Tired...",
}


def make_speech_bubble(text):
    """Crisp white pixel speech bubble with navy outline and tiny tail."""
    navy = hex_c("#233349")
    tw = measure_tiny_text(text, scale=1, tracking=1)
    bw, bh = tw + 8, 14
    b = Canvas(bw, bh)
    b.rect(2, 1, bw - 4, 10, hex_c("#FFFFFF"), False)
    b.rect(1, 2, bw - 2, 8, hex_c("#FFFFFF"), False)
    b.rect(2, 0, bw - 4, 1, navy, False)
    b.rect(2, 11, bw - 4, 1, navy, False)
    b.rect(0, 2, 1, 8, navy, False)
    b.rect(bw - 1, 2, 1, 8, navy, False)
    for px, py in ((1, 1), (bw - 2, 1), (1, 10), (bw - 2, 10)):
        b.set(px, py, navy, False)
    # Tail at bottom-left
    b.rect(7, 11, 5, 1, navy, False)
    b.rect(8, 12, 3, 1, navy, False)
    b.rect(9, 13, 1, 1, navy, False)
    b.rect(8, 11, 3, 1, hex_c("#FFFFFF"), False)
    b.rect(9, 12, 1, 1, hex_c("#FFFFFF"), False)
    draw_tiny_text(b, 4, 3, text, navy, scale=1, tracking=1)
    return b.scale_nearest(2)


def generate_speech_bubbles():
    lines = [
        "// Auto-generated by scripts/generate_assets.py — contextual Pip speech bubbles",
        "export const BUBBLES = {",
    ]
    for slug, text in SPEECH_PHRASES.items():
        b = make_speech_bubble(text)
        rel = f"sprites/bubble_say_{slug}.png"
        b.save_png(os.path.join(SPRITES_DIR, f"bubble_say_{slug}.png"))
        lines.append(f'  {slug}: {{ src: "{rel}", w: {b.w}, h: {b.h}, text: "{text}" }},')
    lines.append("}")
    with open(os.path.join(ROOT, "watchface", "speech_manifest.js"), "w") as f:
        f.write("\n".join(lines) + "\n")


def generate_fonts():
    palettes = {
        "day": hex_c("#233349"),
        "night": hex_c("#FFFFFF"),
        "sunrise": hex_c("#FFF0D6"),
        "sunset": hex_c("#FFE8C2"),
        "aod": hex_c("#BAC4D2"),
        "aod_dim": hex_c("#838D9C"),
    }
    for pal_name, col in (("day", palettes["day"]), ("night", palettes["night"]),
                          ("sunrise", palettes["sunrise"]), ("sunset", palettes["sunset"]),
                          ("aod", palettes["aod"])):
        for ch, grid in CLOCK_6X7.items():
            c = Canvas(len(grid[0]), len(grid))
            for y, row in enumerate(grid):
                for x, bit in enumerate(row):
                    if bit == "#":
                        c.set(x, y, col, False)
            c.scale_nearest(8).save_png(os.path.join(FONT_DIR, f"clk_{pal_name}_{'colon' if ch == ':' else ch}.png"))
        for label in ("AM", "PM"):
            c = Canvas(12, 5)
            draw_tiny_text(c, 0, 0, label, col, scale=1, tracking=1)
            c.scale_nearest(4).save_png(os.path.join(FONT_DIR, f"clk_{pal_name}_{label.lower()}.png"))

    char_map = {"dot": "•", "pct": "%", "dash": "-", "colon": ":"}
    for pal_name, col in (("day", palettes["day"]), ("night", palettes["night"]),
                          ("sunrise", palettes["sunrise"]), ("sunset", palettes["sunset"]),
                          ("aod", palettes["aod_dim"])):
        for key in list("ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789") + ["dot", "pct", "dash", "colon"]:
            c = Canvas(5, 5)
            for y, row in enumerate(FONT_5X5[char_map.get(key, key)]):
                for x, bit in enumerate(row):
                    if bit == "#":
                        c.set(x, y, col, False)
            c.scale_nearest(3).save_png(os.path.join(FONT_DIR, f"sm_{pal_name}_{key}.png"))

    for pal_name, col in (("day", palettes["day"]), ("night", palettes["night"]),
                          ("sunrise", palettes["sunrise"]), ("sunset", palettes["sunset"])):
        c = Canvas(17, 5)
        draw_tiny_text(c, 0, 0, "BPM", col, scale=1, tracking=1)
        c.scale_nearest(3).save_png(os.path.join(FONT_DIR, f"hud_{pal_name}_bpm.png"))

        hc = from_grid([".##.##.", "#######", "#######", ".#####.", "..###..", "...#..."], {"#": col})
        hc.scale_nearest(3).save_png(os.path.join(FONT_DIR, f"hud_{pal_name}_heart.png"))

        bat = Canvas(11, 7)
        bat.rect(0, 0, 10, 1, col, False); bat.rect(0, 6, 10, 1, col, False)
        bat.rect(0, 0, 1, 7, col, False); bat.rect(9, 0, 1, 7, col, False)
        bat.rect(10, 2, 1, 3, col, False)
        bat.scale_nearest(3).save_png(os.path.join(FONT_DIR, f"hud_{pal_name}_battery.png"))


# ---------------------------------------------------------------------------
# 5b. Overlay UI: Photo Viewer, Gear, PIC Badge, Settings Panel & Stat Icons
# ---------------------------------------------------------------------------

CREAM = hex_c("#FAF8F0")
NAVY = hex_c("#233349")
DARK_NAVY = hex_c("#162238")
GOLD = hex_c("#FFE156")
DIM_CREAM = hex_c("#B8C0CC")
CORAL = hex_c("#D9433B")


def save_pixel_label(path, text, scale=2, col=CREAM, pad_x=2, pad_y=2):
    tw = measure_tiny_text(text, scale=scale, tracking=1)
    c = Canvas(tw + pad_x * 2, 5 * scale + pad_y * 2)
    draw_tiny_text(c, pad_x, pad_y, text, col, scale=scale, tracking=1)
    c.save_png(path)
    return c.w, c.h


def _in_rounded(x, y, w, h, r):
    cx = min(max(x, r), w - r)
    cy = min(max(y, r), h - r)
    return (x - cx) ** 2 + (y - cy) ** 2 <= r * r


def generate_ui_overlays():
    os.makedirs(SETTINGS_DIR, exist_ok=True)
    settings_labels = {}
    settings_values = {}
    stat_labels = {}

    def add_label(target, key, path, text, scale=2, col=CREAM, pad_x=2, pad_y=2):
        w, h = save_pixel_label(path, text, scale, col, pad_x, pad_y)
        rel = os.path.relpath(path, ASSETS_DIR).replace(os.sep, "/")
        target[key] = {"src": rel, "w": w, "h": h}

    # Small pixel-art gear (24x24) at top-left
    gear = Canvas(12, 12)
    for rx, ry in ((5, 0), (5, 10), (0, 5), (10, 5),
                   (1, 1), (9, 1), (1, 9), (9, 9)):
        gear.rect(rx, ry, 2, 2, CREAM)
    gear.circle(6, 6, 4.3, CREAM)
    gear.circle(6, 6, 2.6, DARK_NAVY)
    gear.circle(6, 6, 1.2, GOLD)
    add_outline(gear, hex_c("#101B2E")).scale_nearest(2).save_png(
        os.path.join(UI_DIR, "gear_icon.png")
    )

    # Rounded retro Polaroid frame for the tap-to-enlarge viewer (332x368,
    # transparent 300x300 window at 16,16 + wide chin + washi tape)
    fw, fh = 332, 368
    zf = Canvas(fw, fh)
    rad = 40.0
    shadow = (8, 16, 28, 115)
    tape = (248, 240, 200, 180)
    for y in range(fh):
        for x in range(fw):
            if _in_rounded(x - 6, y - 7, fw, fh, rad):
                zf.set(x, y, shadow)
    for y in range(fh):
        for x in range(fw):
            if not _in_rounded(x, y, fw, fh, rad):
                continue
            if 16 <= x <= 315 and 16 <= y <= 315:
                zf.set(x, y, (0, 0, 0, 0), False)  # truly transparent photo window
                continue
            inner_border = (13 <= x <= 318 and 13 <= y <= 318)
            outer_border = not _in_rounded(x - 3, y - 3, fw - 6, fh - 6, rad - 3)
            zf.set(x, y, NAVY if (inner_border or outer_border) else CREAM)
    zf.rect(140, 0, 52, 13, tape)
    draw_tiny_text(zf, 146, 335, "PIP", NAVY, scale=2, tracking=1)
    zf.rect(193, 336, 4, 4, CORAL)
    zf.rect(194, 340, 2, 2, CORAL)
    zf.save_png(os.path.join(UI_DIR, "zoom_frame.png"))

    # Close badge (28x28) for enlarged photo
    cb = Canvas(28, 28)
    cb.circle(14, 14, 12, hex_c("#162238", 240))
    cb.circle(14, 14, 11, CREAM)
    cb.circle(14, 14, 9.5, CORAL)
    for d in range(-4, 5):
        cb.set(14 + d, 14 + d, CREAM, False)
        cb.set(14 + d, 14 - d, CREAM, False)
        cb.set(14 + d, 13 + d, CREAM, False)
        cb.set(14 + d, 13 - d, CREAM, False)
    cb.save_png(os.path.join(UI_DIR, "close_badge.png"))

    # Subtle prev / next chevrons (20x28)
    for name, flip in (("nav_prev", False), ("nav_next", True)):
        nv = Canvas(10, 14)
        for i in range(5):
            x = 3 + i if not flip else 6 - i
            nv.rect(x, 4 + i, 1, 1, CREAM)
            nv.rect(x, 9 - i, 1, 1, CREAM)
        add_outline(nv, hex_c("#152238")).scale_nearest(2).save_png(
            os.path.join(UI_DIR, f"{name}.png")
        )

    # Settings panel (340x300): dark navy card with cream + gold pixel borders
    sp = Canvas(340, 300)
    for y in range(300):
        for x in range(340):
            if not _in_rounded(x, y, 340, 300, 14):
                continue
            if not _in_rounded(x - 2, y - 2, 336, 296, 12):
                sp.set(x, y, CREAM, False)
            elif not _in_rounded(x - 4, y - 4, 332, 292, 10):
                sp.set(x, y, GOLD, False)
            else:
                sp.set(x, y, DARK_NAVY, False)
    sep = hex_c("#2E4666")
    sp.rect(18, 46, 304, 2, sep, False)
    for ry in (74, 114, 154, 194):
        sp.rect(18, ry, 304, 1, sep, False)
    sp.save_png(os.path.join(SETTINGS_DIR, "panel.png"))

    # Settings header, row labels, values & chevron
    add_label(settings_labels, "title", os.path.join(SETTINGS_DIR, "title.png"), "SETTINGS", 3, GOLD)
    for key, txt in (
        ("left", "LEFT SLOT"), ("right", "RIGHT SLOT"),
        ("album", "MINI ALBUM"), ("scene", "SCENE"), ("office", "OFFICE"),
    ):
        add_label(settings_labels, f"lbl_{key}", os.path.join(SETTINGS_DIR, f"lbl_{key}.png"), txt, 2, DIM_CREAM)

    values = {
        "heart_rate": "HEART RATE", "steps": "STEPS", "calories": "CALORIES",
        "stress": "STRESS", "spo2": "SPO2", "battery": "BATTERY",
        "weather": "WEATHER", "tz_mtl": "2ND TZ MTL", "happiness": "PIP HAPPY",
        "on": "ON", "off": "OFF", "auto": "AUTO", "meadow": "MEADOW",
        "beach": "BEACH", "camp": "NIGHT CAMP",
        "office_auto": "AUTO", "vacation": "VACATION",
    }
    for key, txt in values.items():
        add_label(settings_values, key, os.path.join(SETTINGS_DIR, f"val_{key}.png"), txt, 3, CREAM)

    ch = Canvas(6, 9)
    for i in range(4):
        ch.set(1 + i, 1 + i, GOLD, False)
        ch.set(1 + i, 7 - i, GOLD, False)
    ch.scale_nearest(2).save_png(os.path.join(SETTINGS_DIR, "chevron.png"))

    # CLOSE button (180x30) with coral pixel border
    cl = Canvas(180, 30)
    for y in range(30):
        for x in range(180):
            if not _in_rounded(x, y, 180, 30, 8):
                continue
            if not _in_rounded(x - 2, y - 2, 176, 26, 6):
                cl.set(x, y, CORAL, False)
            else:
                cl.set(x, y, hex_c("#2A1D2C"), False)
    tw = measure_tiny_text("X CLOSE", scale=2, tracking=1)
    draw_tiny_text(cl, (180 - tw) // 2, 10, "X CLOSE", CREAM, scale=2, tracking=1)
    cl.save_png(os.path.join(SETTINGS_DIR, "close_btn.png"))

    # Larger pixel stat icons (24x21) + short suffix labels (scale 2)
    stat_grids = {
        "heart": [".##..##.", "########", "########", ".######.", "..####..", "...##...", "...##..."],
        "steps": ["..##....", ".####...", "..###...", "...###..", "....###.", "...####.", "....##.."],
        "calories": ["...##...", "..####..", ".######.", ".######.", "..#####.", "...###..", "....#..."],
        "stress": ["#..##..#", ".#....#.", "..####..", "#......#", ".#....#.", "#..##..#", "........"],
        "spo2": ["..####..", ".######.", "##O####.", "##O####.", ".######.", "..####..", "...##..."],
        "battery": [".######.", "#......#", "#.####.#", "#.####.#", "#......#", "#......#", ".######."],
        "weather": ["....##..", "..##.##.", ".#######", "########", "########", ".######.", "........"],
        "clock": ["..####..", ".#....#.", "#..##..#", "#..##..#", "#......#", ".#....#.", "..####.."],
        "happy": [".##..##.", "########", "########", ".######.", ".#....#.", "..####..", "...##..."],
    }
    stat_label_keys = {
        "bpm": "BPM", "steps": "STP", "kcal": "KCAL", "stress": "STR",
        "spo2": "O2%", "pct": "%", "temp": "C", "mtl": "MTL", "happy": "HAP",
    }
    for pal_name, col in (("day", NAVY), ("night", CREAM),
                          ("sunrise", hex_c("#FFF0D6")), ("sunset", hex_c("#FFE8C2"))):
        for key, rows in stat_grids.items():
            icon = Canvas(8, 7)
            for y, row in enumerate(rows):
                for x, bit in enumerate(row):
                    if bit == "#":
                        icon.set(x, y, col, False)
                    elif bit == "O":
                        icon.set(x, y, hex_c("#4CC9F0"), False)
            icon.scale_nearest(3).save_png(os.path.join(UI_DIR, f"stat_{pal_name}_{key}.png"))
        for key, txt in stat_label_keys.items():
            add_label(
                stat_labels, f"{pal_name}:{key}",
                os.path.join(UI_DIR, f"stat_{pal_name}_lbl_{key}.png"),
                txt, 2, col, pad_x=0, pad_y=0,
            )

    # Manifest so watchface/index.js always uses exact label dimensions (no stretching)
    import json
    manifest_path = os.path.join(ROOT, "watchface", "settings_manifest.js")
    with open(manifest_path, "w") as f:
        f.write("// Auto-generated by scripts/generate_assets.py — do not edit manually\n")
        for name, data in (("SETTINGS_LABELS", settings_labels),
                           ("SETTINGS_VALUES", settings_values),
                           ("STAT_LABELS", stat_labels)):
            f.write(f"export const {name} = {json.dumps(data, sort_keys=True)}\n")


# ---------------------------------------------------------------------------
# 6. High-Res Album Masters + Tilted Polaroid Sample Photos (152x180, +6°)
# ---------------------------------------------------------------------------

def extract_real_dog_square():
    if not os.path.exists(DEFAULT_REF_IMAGE):
        return None
    tmp_bmp = "/tmp/pip_real_crop2.bmp"
    try:
        subprocess.run(
            ["sips", "-s", "format", "bmp", "-c", "72", "72", "--cropOffset", "513", "1221",
             DEFAULT_REF_IMAGE, "--out", tmp_bmp],
            check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
        buf, bw, bh = load_bmp(tmp_bmp)
        c = Canvas(bw, bh)
        c.buf = buf
        return c.resize_bilinear(PHOTO_MASTER_SIZE, PHOTO_MASTER_SIZE)
    except Exception:
        return None
    finally:
        if os.path.exists(tmp_bmp):
            os.remove(tmp_bmp)


def make_mini_scene_square(idx):
    pip_idle = _base_pip("up", "open", "happy", "normal", 0)
    pip_exc = _base_pip("bigwag", "happy", "pant", "lifted", 0)
    pip_slp = make_sleeping_pip(0)
    cfgs = {
        0: ("day", "meadow", pip_idle, None), 1: ("day", "beach", pip_exc, "sun"),
        2: ("sunset", "meadow", pip_idle, "heart"), 3: ("night", "camp", pip_slp, "moon"),
        4: ("day", "snow", pip_idle, "santa"), 5: ("sunrise", "meadow", pip_exc, "sun"),
        6: ("sunset", "beach", pip_idle, "heart"), 7: ("night", "meadow", pip_slp, "moon"),
        8: ("day", "meadow", pip_exc, "party"), 9: ("day", "camp", pip_idle, "bone"),
    }
    phase, scene, sprite, extra = cfgs[idx]
    bg = Canvas(74, 74)
    draw_sky_gradient(bg, phase, 48)
    if phase == "night":
        for sx, sy in ((10, 10), (22, 16), (54, 12), (64, 24), (38, 8)):
            bg.set(sx, sy, hex_c("#FFF8DC"))
    ground_cols = {
        "meadow": hex_c("#264234") if phase == "night" else hex_c("#69A744"),
        "beach": hex_c("#A6926E") if phase == "night" else hex_c("#F5DCA0"),
        "camp": hex_c("#1E362B") if phase == "night" else hex_c("#476F4F"),
        "snow": hex_c("#E4F2FF"),
    }
    bg.rect(0, 48, 74, 26, ground_cols[scene], False)
    if scene == "beach":
        bg.rect(0, 40, 74, 8, hex_c("#2589C8"), False)
        bg.rect(0, 47, 74, 2, hex_c("#F2FBFF"), False)
    if extra == "sun":
        bg.circle(13, 13, 5.5, hex_c("#FFE156"))
    elif extra == "moon":
        bg.circle(57, 13, 5.2, hex_c("#FFF4B8"))
        bg.circle(59, 12, 4.4, SKY_PALETTES["night"][0])
    bg.blit(sprite, 11, 16)
    if extra == "heart":
        bg.rect(52, 12, 4, 4, hex_c("#EE4266"))
        bg.rect(57, 12, 4, 4, hex_c("#EE4266"))
        bg.rect(53, 15, 7, 3, hex_c("#EE4266"))
        bg.rect(55, 18, 3, 2, hex_c("#EE4266"))
    elif extra == "santa":
        bg.rect(28, 22, 14, 4, hex_c("#D93832")); bg.rect(31, 18, 8, 4, hex_c("#D93832"))
        bg.rect(27, 25, 16, 2, hex_c("#FFFFFF"))
    elif extra == "party":
        for row in range(7):
            hw = max(1, row + 1)
            bg.rect(33 - hw // 2, 16 + row, hw, 1, hex_c("#F72585" if row % 2 else "#FFD94A"))
    return bg.resize_bilinear(PHOTO_MASTER_SIZE, PHOTO_MASTER_SIZE)


def generate_photos():
    os.makedirs(PHOTOS_DIR, exist_ok=True)
    # Remove any old photos/thumbs so manifest stays clean
    for old in os.listdir(PHOTOS_DIR):
        if (old.startswith("photo_") or old.startswith("thumb_")) and old.endswith(".png"):
            os.remove(os.path.join(PHOTOS_DIR, old))

    real_sq = extract_real_dog_square()
    for i in range(10):
        sq = real_sq if (i == 0 and real_sq is not None) else make_mini_scene_square(i)
        # Crisp 300x300 master used by the tap-to-enlarge viewer
        save_png(sq.buf, sq.w, sq.h, os.path.join(PHOTOS_DIR, f"photo_{i}.png"))
        # Small tilted Polaroid thumbnail cleanly downsampled from the master
        pol_buf, pw, ph = make_tilted_polaroid(sq.buf, sq.w, sq.h)
        save_png(pol_buf, pw, ph, os.path.join(PHOTOS_DIR, f"thumb_{i}.png"))

    with open(MANIFEST_PATH, "w") as f:
        f.write("// Auto-generated by scripts/generate_assets.py / scripts/add_photos.py\n")
        f.write("export const PHOTO_COUNT = 10\n")


# ---------------------------------------------------------------------------
# 7. Composite 466x466 Preview & 314x314 Watchface Icon
# ---------------------------------------------------------------------------

def load_existing_polaroid(path):
    """Load an actual generated album PNG via sips so the preview stays faithful."""
    if not os.path.exists(path):
        return None
    tmp_bmp = "/tmp/pip_preview_photo.bmp"
    try:
        subprocess.run(
            ["sips", "-s", "format", "bmp", path, "--out", tmp_bmp],
            check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
        buf, bw, bh = load_bmp(tmp_bmp)
        c = Canvas(bw, bh)
        c.buf = buf
        return c
    except Exception:
        return None
    finally:
        if os.path.exists(tmp_bmp):
            os.remove(tmp_bmp)


def load_png_canvas(path):
    with tempfile.TemporaryDirectory(prefix="pip-preview-") as tmp_dir:
        bmp_path = os.path.join(tmp_dir, "sprite.bmp")
        subprocess.run(
            ["sips", "-s", "format", "bmp", path, "--out", bmp_path],
            check=True,
            stdout=subprocess.DEVNULL,
        )
        buf, width, height = load_bmp(bmp_path)
    canvas = Canvas(width, height)
    canvas.buf = buf
    return canvas


def render_preview_and_icon():
    comp = Canvas(466, 466)
    sky = Canvas(233, 233); draw_sky_gradient(sky, "day", 233)
    comp.blit(sky.scale_nearest(2), 0, 0)

    # Ground meadow
    g = Canvas(233, 100)
    for x in range(233):
        hy = 15 + int(round(math.sin((x + 15) * 0.025) * 4 + math.cos(x * 0.05) * 2))
        for y in range(hy, 100):
            dy = y - hy
            col = hex_c("#89C256") if dy < 16 else (hex_c("#69A744") if dy < 38 else (hex_c("#4F8B36") if dy < 60 else hex_c("#3E7129")))
            g.set(x, y, col, False)
    for fx, fy in ((48, 32), (56, 40), (38, 45), (178, 39), (186, 32), (168, 47)):
        draw_pixel_flower(g, fx, fy, hex_c("#FFFDF6"), hex_c("#F7B538"), hex_c("#3C7029"))
    comp.blit(g.scale_nearest(2), 0, 266)

    # Sun + clouds
    sun = Canvas(30, 30)
    sun.circle(14.5, 14.5, 7.2, hex_c("#FFD038")); sun.circle(14.5, 14.5, 6.1, hex_c("#FFE156")); sun.circle(13.5, 13.5, 3.5, hex_c("#FFF5A5"))
    for rx, ry, rw, rh in ((14, 2, 2, 4), (14, 24, 2, 4), (2, 14, 4, 2), (24, 14, 4, 2), (6, 6, 2, 2), (22, 6, 2, 2), (6, 22, 2, 2), (22, 22, 2, 2)):
        sun.rect(rx, ry, rw, rh, hex_c("#FFD038"))
    comp.blit(sun.scale_nearest(2), 62, 106)

    def make_cloud_tmp(w, h, bumps):
        cl = Canvas(w, h)
        for cx, cy, rx, ry in bumps:
            cl.ellipse(cx, cy, rx, ry, hex_c("#FFFFFF"))
        return cl.scale_nearest(2)
    comp.blit(make_cloud_tmp(42, 16, [(11, 10, 8, 5), (21, 7, 9, 6), (31, 10, 8, 5), (21, 11, 17, 4)]), 324, 96)
    comp.blit(make_cloud_tmp(28, 12, [(8, 8, 5, 4), (14, 5, 6, 4), (20, 8, 5, 3), (14, 9, 10, 2)]), 52, 198)

    navy = hex_c("#233349")
    draw_tiny_text(comp, 138, 70, "WED • DEC 09", navy, scale=3, tracking=1)
    cx = 136
    for ch in ("1", ":", "0", "0"):
        grid = CLOCK_6X7[ch]
        for gy, row in enumerate(grid):
            for gx, bit in enumerate(row):
                if bit == "#":
                    comp.rect(cx + gx * 8, 108 + gy * 8, 8, 8, navy, False)
        cx += (len(grid[0]) + 1) * 8
    draw_tiny_text(comp, cx + 2, 144, "PM", navy, scale=4, tracking=1)

    # Pip (shifted slightly left to give the bigger album breathing room)
    if os.path.exists(DOG_SPRITESHEET_PATH):
        comp.blit(load_png_canvas(os.path.join(SPRITES_DIR, "pip_idle_0.png")), 138, 174)
    else:
        comp.blit(_base_pip("up", "open", "happy", "normal", 0).scale_nearest(3), 138, 200)

    # Bigger tilted Polaroid photo thumbnail (152x180, +6° tilt, NO X button!)
    pol = load_existing_polaroid(os.path.join(PHOTOS_DIR, "thumb_0.png"))
    if pol is None:
        sq = extract_real_dog_square() or make_mini_scene_square(0)
        pol_buf, pw, ph = make_tilted_polaroid(sq.buf, sq.w, sq.h)
        pol = Canvas(pw, ph); pol.buf = pol_buf
    comp.blit(pol, ALBUM_X, ALBUM_Y)

    # Discreet gear at the top edge
    gear = load_existing_polaroid(os.path.join(UI_DIR, "gear_icon.png"))
    if gear is not None:
        comp.blit(gear, 100, 46)

    # Bottom status bar
    for y, row in enumerate([".##.##.", "#######", "#######", ".#####.", "..###..", "...#..."]):
        for x, bit in enumerate(row):
            if bit == "#":
                comp.rect(112 + x * 3, 367 + y * 3, 3, 3, navy, False)
    draw_tiny_text(comp, 140, 368, "72 BPM", navy, scale=3, tracking=1)
    comp.rect(256, 366, 30, 3, navy, False); comp.rect(256, 384, 30, 3, navy, False)
    comp.rect(256, 366, 3, 21, navy, False); comp.rect(283, 366, 3, 21, navy, False)
    comp.rect(286, 372, 3, 9, navy, False); comp.rect(261, 371, 18, 11, navy, False)
    draw_tiny_text(comp, 296, 368, "84%", navy, scale=3, tracking=1)

    # Circular AMOLED mask
    preview = Canvas(466, 466)
    for y in range(466):
        for x in range(466):
            if (x - 232.5) ** 2 + (y - 232.5) ** 2 <= 233.0 ** 2:
                i = (y * 466 + x) * 4
                preview.buf[i:i + 4] = comp.buf[i:i + 4]
    preview.save_png(os.path.join(ASSETS_DIR, "preview_466.png"))
    preview.resize_bilinear(314, 314).save_png(os.path.join(ASSETS_DIR, "icon.png"))


def main(keep_photos=False):
    print("Generating animated Pip Pixel Pet assets for", TARGET, "...")
    for d in (ASSETS_DIR, PHOTOS_DIR, SPRITES_DIR, BG_DIR, FONT_DIR, UI_DIR):
        os.makedirs(d, exist_ok=True)
    # Remove legacy flat bg_*.png & old toggle UI badges so bundle stays clean & tiny
    for fn in os.listdir(BG_DIR):
        if fn.startswith("bg_") and fn.endswith(".png"):
            os.remove(os.path.join(BG_DIR, fn))
    for fn in (
        "pic_close_btn.png",
        "polaroid_frame.png",
        "album_mount_meadow.png",
        "album_mount_beach.png",
        "album_mount_camp.png",
        "album_mount_office.png",
    ):
        p = os.path.join(UI_DIR, fn)
        if os.path.exists(p):
            os.remove(p)
    for fn in ("pip_blink.png", "pip_poke.png", "holiday_tree.png", "holiday_ramadan.png"):
        p = os.path.join(SPRITES_DIR, fn)
        if os.path.exists(p):
            os.remove(p)

    generate_layered_skies()
    generate_office_scene()
    generate_layered_grounds()
    generate_animated_env()
    generate_pip_sprites()
    if os.path.exists(DOG_SPRITESHEET_PATH):
        from import_dog_spritesheet import import_sheet

        import_sheet(Path(DOG_SPRITESHEET_PATH), Path(SPRITES_DIR))
    generate_overlays()
    import_holiday_sheet(Path(HOLIDAY_SPRITESHEET_PATH), Path(SPRITES_DIR))
    generate_speech_bubbles()
    generate_fonts()
    generate_ui_overlays()
    if keep_photos:
        print("Keeping existing user Polaroid photos & photo_manifest.js untouched.")
    else:
        generate_photos()
    render_preview_and_icon()
    print("Done! All animated layers, Pip poses, props & speech bubbles generated cleanly.")


if __name__ == "__main__":
    main(keep_photos="--keep-photos" in sys.argv)
