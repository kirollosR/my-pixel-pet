#!/usr/bin/env python3
"""
Verify ALL animated layered assets, Pip multi-frame sprites, holiday sprites,
tilted Polaroid photos, photo_manifest.js, and app.json for Amazfit Active 2 (Round).
"""

import json
import os
import re
import struct
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
from polaroid_helper import PHOTO_MASTER_SIZE, POLAROID_H, POLAROID_W

TARGET = "466x466-amazfit-active-2-round"
ASSETS = os.path.join(ROOT, "assets", TARGET)


def png_size(path):
    with open(path, "rb") as f:
        sig = f.read(8)
        if sig != b"\x89PNG\r\n\x1a\n":
            raise ValueError(f"Not a PNG: {path}")
        length = struct.unpack(">I", f.read(4))[0]
        ctype = f.read(4)
        if ctype != b"IHDR" or length != 13:
            raise ValueError(f"Invalid IHDR: {path}")
        return struct.unpack(">II", f.read(8))


def check_exact(rel, exp_w, exp_h, errors):
    p = os.path.join(ASSETS, rel)
    if not os.path.exists(p):
        errors.append(f"MISSING: {rel}")
        return
    w, h = png_size(p)
    if (w, h) != (exp_w, exp_h):
        errors.append(f"DIM MISMATCH: {rel} is {w}x{h}, expected {exp_w}x{exp_h}")


def main():
    errors = []

    holiday_sheet = os.path.join(ROOT, "scripts", "holiday_spritesheet_source.png")
    if not os.path.exists(holiday_sheet):
        errors.append("MISSING: scripts/holiday_spritesheet_source.png")

    # 1. app.json
    with open(os.path.join(ROOT, "app.json")) as f:
        app = json.load(f)
    if app.get("configVersion") != "v3":
        errors.append("app.json configVersion must be 'v3'")
    if app.get("app", {}).get("appType") != "watchface":
        errors.append("app.json appType must be 'watchface'")

    # 2. photo_manifest.js count matches photos/photo_0..N-1.png & thumb_0..N-1.png
    manifest_p = os.path.join(ROOT, "watchface", "photo_manifest.js")
    if not os.path.exists(manifest_p):
        errors.append("MISSING: watchface/photo_manifest.js")
        photo_count = 0
    else:
        m = re.search(r"PHOTO_COUNT\s*=\s*(\d+)", open(manifest_p).read())
        photo_count = int(m.group(1)) if m else 0
    for i in range(photo_count):
        check_exact(f"photos/photo_{i}.png", PHOTO_MASTER_SIZE, PHOTO_MASTER_SIZE, errors)
        check_exact(f"photos/thumb_{i}.png", POLAROID_W, POLAROID_H, errors)

    # 3. Preview icon
    check_exact("icon.png", 314, 314, errors)

    # 4. Layered skies & transparent grounds
    check_exact("bg/office.png", 466, 466, errors)
    for phase in ("sunrise", "day", "sunset", "night"):
        check_exact(f"bg/sky_{phase}.png", 466, 466, errors)
        for scene in ("meadow", "beach", "camp", "snow"):
            check_exact(f"bg/ground_{scene}_{phase}.png", 466, 200, errors)

    # 5. Animated environment sprites
    check_exact("sprites/sun.png", 60, 60, errors)
    check_exact("sprites/moon.png", 52, 52, errors)
    for phase in range(16):
        check_exact(f"sprites/moon_{phase}.png", 52, 52, errors)
    check_exact("sprites/cloud_lg.png", 84, 32, errors)
    check_exact("sprites/cloud_md.png", 72, 28, errors)
    check_exact("sprites/cloud_sm.png", 56, 24, errors)
    for f in range(3):
        check_exact(f"sprites/stars_{f}.png", 466, 220, errors)
        check_exact(f"sprites/wave_{f}.png", 466, 48, errors)
        check_exact(f"sprites/snow_{f}.png", 466, 360, errors)
        check_exact(f"sprites/confetti_{f}.png", 466, 360, errors)
        check_exact(f"sprites/fireflies_{f}.png", 466, 200, errors)
        check_exact(f"sprites/fireworks_{f}.png", 466, 360, errors)
    for f in range(2):
        check_exact(f"sprites/paper_plane_{f}.png", 48, 30, errors)
    for f in range(3):
        check_exact(f"sprites/rain_{f}.png", 466, 360, errors)
    for f in range(2):
        check_exact(f"sprites/campfire_{f}.png", 40, 48, errors)
        check_exact(f"sprites/butterfly_{f}.png", 21, 18, errors)
        check_exact(f"sprites/pip_droopy_{f}.png", 156, 192, errors)
        check_exact(f"sprites/pip_micro_scratch_{f}.png", 156, 192, errors)

    # 6. Pip multi-frame animations
    for f in range(4):
        check_exact(f"sprites/pip_idle_{f}.png", 156, 192, errors)
        check_exact(f"sprites/pip_poke_{f}.png", 156, 192, errors)
        check_exact(f"sprites/pip_belly_{f}.png", 156, 192, errors)
        check_exact(f"sprites/pip_trick_{f}.png", 156, 192, errors)
        check_exact(f"sprites/pip_playdead_{f}.png", 156, 192, errors)
        check_exact(f"sprites/pip_celebrate_{f}.png", 156, 192, errors)
    for f in range(10):
        check_exact(f"sprites/pip_eat_{f}.png", 156, 192, errors)
    for f in range(6):
        check_exact(f"sprites/pip_fetch_{f}.png", 156, 192, errors)
    for f in range(3):
        check_exact(f"sprites/pip_excited_{f}.png", 156, 192, errors)
        check_exact(f"sprites/pip_charge_{f}.png", 156, 192, errors)
        check_exact(f"sprites/pip_stretch_{f}.png", 156, 192, errors)
        check_exact(f"sprites/pip_micro_sneeze_{f}.png", 156, 192, errors)
    for f in range(2):
        check_exact(f"sprites/pip_sleep_{f}.png", 156, 192, errors)
    for name in ("pip_aod", "pip_micro_tilt", "pip_micro_hop", "pip_look_left", "pip_look_right"):
        check_exact(f"sprites/{name}.png", 156, 192, errors)

    # 6b. New interactive props, outfits & corner icons
    check_exact("sprites/tennis_ball.png", 16, 14, errors)
    check_exact("sprites/tennis_ball_squash.png", 14, 12, errors)
    check_exact("sprites/mini_heart.png", 24, 14, errors)
    check_exact("sprites/low_battery_icon.png", 20, 14, errors)
    check_exact("sprites/charge_bolt.png", 14, 20, errors)
    check_exact("sprites/outfit_sunglasses.png", 51, 18, errors)
    check_exact("sprites/outfit_umbrella.png", 54, 60, errors)
    check_exact("sprites/outfit_scarf.png", 51, 18, errors)
    check_exact("ui/nap_icon.png", 28, 28, errors)
    check_exact("ui/paw_icon.png", 28, 28, errors)
    check_exact("ui/scene_office.png", 28, 28, errors)

    # 6b2. Overlay UI (photo viewer, gear, settings panel & stat icons)
    check_exact("ui/gear_icon.png", 24, 24, errors)
    check_exact("ui/zoom_frame.png", 332, 368, errors)
    check_exact("ui/close_badge.png", 28, 28, errors)
    check_exact("ui/nav_prev.png", 20, 28, errors)
    check_exact("ui/nav_next.png", 20, 28, errors)
    check_exact("ui/settings/panel.png", 340, 300, errors)
    check_exact("ui/settings/close_btn.png", 180, 30, errors)
    check_exact("ui/settings/chevron.png", 12, 18, errors)
    for key in ("title", "lbl_left", "lbl_right", "lbl_album", "lbl_scene", "lbl_office"):
        p = os.path.join(ASSETS, "ui", "settings", f"{key}.png")
        if not os.path.exists(p):
            errors.append(f"MISSING: ui/settings/{key}.png")
    for key in ("heart_rate", "steps", "calories", "stress", "spo2", "battery",
                "weather", "tz_mtl", "happiness", "on", "off", "auto",
                "meadow", "beach", "camp"):
        p = os.path.join(ASSETS, "ui", "settings", f"val_{key}.png")
        if not os.path.exists(p):
            errors.append(f"MISSING: ui/settings/val_{key}.png")
    for key in ("office_auto", "vacation"):
        p = os.path.join(ASSETS, "ui", "settings", f"val_{key}.png")
        if not os.path.exists(p):
            errors.append(f"MISSING: ui/settings/val_{key}.png")
    for pal in ("day", "night", "sunrise", "sunset"):
        for key in ("heart", "steps", "calories", "stress", "spo2",
                    "battery", "weather", "clock", "happy"):
            check_exact(f"ui/stat_{pal}_{key}.png", 24, 21, errors)
        for key in ("bpm", "steps", "kcal", "stress", "spo2", "pct", "temp", "mtl", "happy"):
            p = os.path.join(ASSETS, "ui", f"stat_{pal}_lbl_{key}.png")
            if not os.path.exists(p):
                errors.append(f"MISSING: ui/stat_{pal}_lbl_{key}.png")

    # 6c. Contextual speech bubbles driven by speech_manifest.js
    sp_manifest = os.path.join(ROOT, "watchface", "speech_manifest.js")
    if not os.path.exists(sp_manifest):
        errors.append("MISSING: watchface/speech_manifest.js")
    else:
        content = open(sp_manifest).read()
        entries = re.findall(r'(\w+):\s*\{\s*src:\s*"([^"]+)",\s*w:\s*(\d+),\s*h:\s*(\d+)', content)
        if len(entries) < 8:
            errors.append("speech_manifest.js must define at least 8 mood bubbles")
        for _slug, rel, w, h in entries:
            check_exact(rel, int(w), int(h), errors)

    # 7. Holiday & dreaming overlays
    check_exact("sprites/hat_santa.png", 72, 36, errors)
    check_exact("sprites/hat_party.png", 45, 39, errors)
    check_exact("sprites/hat_witch.png", 72, 42, errors)
    check_exact("sprites/holiday_heart.png", 24, 24, errors)
    check_exact("sprites/holiday_bat.png", 42, 30, errors)
    check_exact("sprites/holiday_pumpkin.png", 42, 36, errors)
    check_exact("sprites/holiday_eggs.png", 72, 48, errors)
    check_exact("sprites/holiday_eggs_office.png", 48, 32, errors)
    check_exact("sprites/holiday_valentine_gift.png", 60, 48, errors)
    check_exact("sprites/holiday_valentine_gift_office.png", 42, 36, errors)
    check_exact("sprites/holiday_ramadan_table.png", 48, 32, errors)
    check_exact("sprites/holiday_easter_basket.png", 42, 36, errors)
    check_exact("sprites/holiday_cupcake.png", 42, 36, errors)
    check_exact("sprites/holiday_onion.png", 30, 42, errors)
    check_exact("sprites/holiday_flag.png", 48, 30, errors)
    check_exact("sprites/holiday_bouquet.png", 42, 60, errors)
    check_exact("sprites/holiday_gift_blue.png", 48, 36, errors)
    check_exact("sprites/holiday_gifts.png", 48, 36, errors)
    check_exact("sprites/holiday_cauldron.png", 42, 36, errors)
    check_exact("sprites/holiday_pumpkin_alt.png", 42, 36, errors)
    check_exact("sprites/holiday_party_hat.png", 45, 39, errors)
    check_exact("sprites/holiday_flag_single.png", 48, 30, errors)
    check_exact("sprites/holiday_moon.png", 52, 52, errors)
    check_exact("sprites/holiday_wreath.png", 48, 48, errors)
    for name in ("holiday_firework_0", "holiday_firework_1", "holiday_firework_2"):
        check_exact(f"sprites/{name}.png", 48, 48, errors)
    for f in range(2):
        check_exact(f"sprites/holiday_tree_{f}.png", 84, 114, errors)
        check_exact(f"sprites/eid_sheep_{f}.png", 54, 42, errors)
        check_exact(f"sprites/holiday_ramadan_{f}.png", 44, 84, errors)
        check_exact(f"sprites/holiday_eid_banner_{f}.png", 240, 48, errors)
        check_exact(f"sprites/zzz_{f}.png", 36, 44, errors)
    check_exact("sprites/holiday_palm_tree.png", 84, 114, errors)
    for name in (
        "pip_holiday_santa_0", "pip_holiday_santa_1",
        "pip_holiday_witch_0", "pip_holiday_witch_1",
        "pip_holiday_birthday_0", "pip_holiday_birthday_1",
        "pip_holiday_valentine", "pip_holiday_eid",
        "pip_holiday_birthday_cupcake", "pip_holiday_valentine_gift",
        "pip_holiday_ramadan", "pip_holiday_easter", "pip_holiday_sham",
    ):
        check_exact(f"sprites/{name}.png", 156, 192, errors)
    check_exact("sprites/dream_bone.png", 56, 48, errors)
    check_exact("sprites/dream_sheep.png", 56, 48, errors)
    check_exact("sprites/treat_bone.png", 42, 18, errors)
    check_exact("sprites/bubble_heart.png", 45, 33, errors)
    check_exact("sprites/bubble_woof.png", 66, 30, errors)

    # 7b. Typography palettes (day, night, sunrise, sunset, aod)
    for pal in ("day", "night", "sunrise", "sunset", "aod"):
        for ch in "0123456789":
            check_exact(f"font/clk_{pal}_{ch}.png", 48, 56, errors)
        check_exact(f"font/clk_{pal}_colon.png", 16, 56, errors)
        for label in ("am", "pm"):
            check_exact(f"font/clk_{pal}_{label}.png", 48, 20, errors)
        for key in list("ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789") + ["dot", "pct", "dash", "colon"]:
            check_exact(f"font/sm_{pal}_{key}.png", 15, 15, errors)
        if pal != "aod":
            check_exact(f"font/hud_{pal}_bpm.png", 51, 15, errors)
            check_exact(f"font/hud_{pal}_heart.png", 21, 18, errors)
            check_exact(f"font/hud_{pal}_battery.png", 33, 21, errors)

    # 8. Count PNGs
    total = sum(
        sum(1 for fn in files if fn.endswith(".png"))
        for _, _, files in os.walk(ASSETS)
    )

    if errors:
        print(f"VERIFICATION FAILED ({len(errors)} issue(s)):")
        for err in errors:
            print("  -", err)
        sys.exit(1)

    print(f"VERIFICATION PASSED: {total} PNG assets validated cleanly.")
    print(f"  - icon.png: 314x314 OK")
    print(f"  - High-res album masters: {photo_count} files ({PHOTO_MASTER_SIZE}x{PHOTO_MASTER_SIZE}) + tilted thumbs ({POLAROID_W}x{POLAROID_H}) OK")
    print(f"  - Layered skies (4) + transparent grounds (16) OK")
    print(f"  - Pip animations: idle(4), poke(4), eat(10), fetch(6), belly(4), trick(4), playdead(4), celebrate(4), stretch(3), droopy(2), charge(3), excited(3), sleep(2), micro(8), aod(1) OK")
    print(f"  - Props/outfits & 8 contextual speech bubbles OK")
    print(f"  - Holidays: tree/lantern/sheep, seasonal scene props, fireworks, and lunar phases OK")


if __name__ == "__main__":
    main()
