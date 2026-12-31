#!/usr/bin/env python3
"""Build a static HTML gallery from the watch face's real PNG assets."""

from datetime import date
from html import escape
import math
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TARGET = "466x466-amazfit-active-2-round"
ASSET_DIR = os.path.join(ROOT, "assets", TARGET)
OUTPUT = os.path.join(ROOT, "SCENE_HOLIDAY_WATCHFACE_PREVIEWS.html")
ASSET_PREFIX = f"assets/{TARGET}/"
RAMADAN_LANTERN = (70, 76, 32, 61)

# Keep these display anchors aligned with SCENE_DECOR in watchface/index.js.
SCENES = {
    "office": {
        "label": "Office",
        "tree": (45, 68, 84, 114),
        "banner": (113, 16),
        "sheep": (62, 310, 72, 56),
        "accent": (48, 176, 314),
        "ramadan_table": (40, 326),
        "valentine_gift": (46, 326, 42, 36),
        "easter_eggs": (36, 282, 48, 32),
        "bouquet": (42, 302, 42, 60),
        "easter_basket": (42, 326, 42, 36),
        "sham_onion": (94, 326, 30, 42),
        "national_flags": ((40, 330), (90, 330)),
        "christmas_gifts": (132, 146, 48, 36),
        "birthday_cupcake": (42, 326, 42, 36),
        "halloween_ground": ((42, 326), (92, 326)),
        "fireworks": ((28, 170), (378, 112)),
    },
    "meadow": {
        "label": "Meadow",
        "tree": (42, 212, 84, 114),
        "banner": (113, 16),
        "sheep": (62, 310, 72, 56),
        "accent": (40, 222, 300),
        "ramadan_table": (40, 326),
        "valentine_gift": (32, 252, 60, 48),
        "easter_eggs": (42, 330, 50, 34),
        "bouquet": (42, 302, 42, 60),
        "christmas_gifts": (45, 326, 48, 36),
        "birthday_cupcake": (42, 304, 42, 36),
        "easter_basket": (92, 336, 34, 29),
        "sham_onion": (118, 332, 18, 31),
        "national_flags": ((40, 330), (90, 330)),
        "halloween_ground": ((40, 300), (92, 326)),
        "fireworks": ((28, 170), (378, 112)),
    },
    "beach": {
        "label": "Beach",
        "tree": (24, 206, 84, 114),
        "banner": (113, 16),
        "sheep": (62, 310, 72, 56),
        "accent": (44, 220, 306),
        "ramadan_table": (40, 326),
        "valentine_gift": (40, 258, 60, 48),
        "easter_eggs": (42, 330, 50, 34),
        "bouquet": (42, 302, 42, 60),
        "christmas_gifts": (45, 326, 48, 36),
        "birthday_cupcake": (40, 306, 42, 36),
        "easter_basket": (92, 336, 34, 29),
        "sham_onion": (118, 332, 18, 31),
        "national_flags": ((40, 330), (90, 330)),
        "halloween_ground": ((40, 306), (92, 326)),
        "fireworks": ((28, 170), (378, 112)),
    },
    "camp": {
        "label": "Night Camp",
        "tree": (30, 208, 84, 114),
        "banner": (113, 16),
        "sheep": (62, 310, 72, 56),
        "accent": (40, 218, 300),
        "ramadan_table": (40, 326),
        "valentine_gift": (32, 252, 60, 48),
        "easter_eggs": (42, 330, 50, 34),
        "bouquet": (42, 302, 42, 60),
        "christmas_gifts": (45, 326, 48, 36),
        "birthday_cupcake": (42, 304, 42, 36),
        "easter_basket": (92, 336, 34, 29),
        "sham_onion": (118, 332, 18, 31),
        "national_flags": ((40, 330), (90, 330)),
        "halloween_ground": ((40, 300), (92, 326)),
        "fireworks": ((28, 170), (378, 112)),
    },
}

# Sample dates are selected on weekdays so the scheduled Office scene is active
# at the 12:00 preview time. Each date has the holiday flags used by the face.
EVENTS = [
    {
        "slug": "christmas",
        "title": "Christmas / winter",
        "date": date(2026, 12, 25),
        "christmas": True,
        "description": "Dec 15–Jan 7 · tree, Santa hat, outdoor snowfall",
    },
    {
        "slug": "new-year",
        "title": "New Year",
        "date": date(2026, 12, 31),
        "christmas": True,
        "new_year": True,
        "description": "Dec 31 and Jan 1 · fireworks; overlaps Christmas",
    },
    {
        "slug": "valentines",
        "title": "Valentine’s Day",
        "date": date(2028, 2, 14),
        "valentines": True,
        "description": "Feb 14 · floating hearts and a scene-placed gift",
    },
    {
        "slug": "ramadan",
        "title": "Ramadan",
        "date": date(2026, 2, 18),
        "ramadan": True,
        "description": "2026–2028 configured dates · fanous beside the clock and iftar tray",
    },
    {
        "slug": "eid-fitr",
        "title": "Eid al-Fitr",
        "date": date(2026, 3, 20),
        "eid": True,
        "description": "2026–2028 configured dates · festive bunting",
    },
    {
        "slug": "eid-adha",
        "title": "Eid al-Adha",
        "date": date(2026, 5, 27),
        "eid": True,
        "eid_adha": True,
        "description": "2026–2028 configured dates · bunting and wandering sheep",
    },
    {
        "slug": "birthday",
        "title": "Birthday",
        "date": date(2026, 11, 20),
        "birthday": True,
        "description": "Nov 20 by default · party hat, cupcake, and confetti",
    },
    {
        "slug": "easter",
        "title": "Easter",
        "date": date(2026, 4, 3),
        "easter": True,
        "description": "Calculated annually · decorated eggs and a spring basket",
    },
    {
        "slug": "sham-el-nessim",
        "title": "Sham el-Nessim",
        "date": date(2026, 4, 13),
        "sham": True,
        "description": "Day after Orthodox Easter · spring basket, decorated eggs, green onion",
    },
    {
        "slug": "mothers-day",
        "title": "Mother’s Day",
        "date": date(2028, 3, 21),
        "mothers_day": True,
        "description": "Mar 21 · scene-ground bouquet",
    },
    {
        "slug": "halloween",
        "title": "Halloween",
        "date": date(2028, 10, 31),
        "halloween": True,
        "description": "Oct 31 · witch hat, bat, and pumpkins",
    },
    {
        "slug": "national-day",
        "title": "Egyptian national days",
        "date": date(2026, 10, 6),
        "national_day": True,
        "description": "Jan 25, Apr 25, Jun 30, Jul 23, Oct 6 · two flags",
    },
]

DAY_NAMES = ["MON", "TUE", "WED", "THU", "FRI", "SAT", "SUN"]
MONTH_NAMES = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN",
               "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]


def js_round(value):
    return math.floor(value + 0.5)


def asset(path, x, y, width, height, alt=""):
    full_path = os.path.join(ASSET_DIR, path)
    if not os.path.isfile(full_path):
        raise FileNotFoundError(f"Required watch asset is missing: {path}")
    return (
        f'<img class="layer" src="{ASSET_PREFIX}{escape(path)}" alt="{escape(alt)}" '
        f'style="left:{x}px;top:{y}px;width:{width}px;height:{height}px">'
    )


def draw_date(sample_date, palette):
    day_name = DAY_NAMES[sample_date.weekday()]
    month_name = MONTH_NAMES[sample_date.month - 1]
    day_text = f"{sample_date.day:02d}"
    text = f"{day_name} • {month_name} {day_text}"
    measured = sum(12 if ch == " " else 13 if ch in ("•", "I") else 18 for ch in text) - 3
    cx = js_round((466 - measured) / 2)
    result = []
    for char in text:
        if char == " ":
            cx += 12
            continue
        key = {"•": "dot"}.get(char, char)
        result.append(asset(f"font/sm_{palette}_{key}.png", cx, 70, 15, 15))
        cx += 13 if char in ("•", "I") else 18
    return "\n".join(result)


def draw_clock(palette, text):
    total_width = sum(24 if char == ":" else 56 for char in text)
    cx = js_round((466 - total_width) / 2)
    result = []
    for char in text:
        is_colon = char == ":"
        width = 16 if is_colon else 48
        key = "colon" if is_colon else char
        result.append(asset(f"font/clk_{palette}_{key}.png", cx, 108, width, 56))
        cx += width + 8
    return "\n".join(result)


def holiday_props(event, scene):
    layout = SCENES[scene]
    x, y, ground_y = layout["accent"]
    props = []

    def add(path, px, py, width, height, label):
        props.append((path, px, py, width, height, label))

    if event.get("christmas"):
        add("sprites/holiday_gifts.png", *layout["christmas_gifts"], "Christmas gifts")
    if event.get("ramadan"):
        table_x, table_y = layout["ramadan_table"]
        add("sprites/holiday_ramadan_table.png", table_x, table_y, 48, 32, "Iftar dates and drink")
    if event.get("new_year") and scene != "office":
        firework_a, firework_b = layout["fireworks"]
        add("sprites/holiday_firework_0.png", *firework_a, 48, 48, "Firework burst")
        add("sprites/holiday_firework_1.png", *firework_b, 48, 48, "Firework burst")
    if event.get("valentines"):
        add("sprites/holiday_heart.png", x, y, 24, 24, "Floating heart")
        add("sprites/holiday_heart.png", x + 56, y + 12, 24, 24, "Floating heart")
        gx, gy, gw, gh = layout["valentine_gift"]
        gift = "sprites/holiday_valentine_gift_office.png" if scene == "office" else "sprites/holiday_valentine_gift.png"
        add(gift, gx, gy, gw, gh, "Valentine gift")
    if event.get("halloween"):
        pumpkin_x, pumpkin_y = layout["halloween_ground"][0]
        cauldron_x, cauldron_y = layout["halloween_ground"][1]
        add("sprites/holiday_bat.png", x + 12, y, 42, 30, "Bat")
        add("sprites/holiday_pumpkin.png", pumpkin_x, pumpkin_y, 42, 36, "Pumpkin")
        add("sprites/holiday_cauldron.png", cauldron_x, cauldron_y, 42, 36, "Witch cauldron")
    if event.get("birthday"):
        add("sprites/holiday_cupcake.png", *layout["birthday_cupcake"], "Birthday cupcake")
    if event.get("easter") or event.get("sham"):
        egg_x, egg_y, egg_w, egg_h = layout["easter_eggs"]
        eggs = "sprites/holiday_eggs_office.png" if scene == "office" else "sprites/holiday_eggs.png"
        add(eggs, egg_x, egg_y, egg_w, egg_h, "Decorated Easter eggs")
        add("sprites/holiday_easter_basket.png", *layout["easter_basket"], "Easter basket")
        if event.get("sham"):
            add("sprites/holiday_onion.png", *layout["sham_onion"], "Sham el-Nessim onion")
    if event.get("mothers_day"):
        add("sprites/holiday_bouquet.png", *layout["bouquet"], "Bouquet")
    if event.get("national_day"):
        for flag_x, flag_y in layout["national_flags"]:
            add("sprites/holiday_flag.png", flag_x, flag_y, 48, 30, "Egyptian flag")
    return [asset(*prop[:5], alt=prop[5]) for prop in props[:4]]


def moon_index(sample_date):
    day_ms = 86400000
    lunar_month = 29.530588853
    known_new_moon = datetime_utc_ms(2000, 1, 6, 18, 14)
    current = datetime_utc_ms(sample_date.year, sample_date.month, sample_date.day, 12, 0)
    age = ((current - known_new_moon) / day_ms) % lunar_month
    return js_round(age / lunar_month * 16) % 16


def datetime_utc_ms(year, month, day, hour, minute):
    from datetime import datetime, timezone
    return int(datetime(year, month, day, hour, minute, tzinfo=timezone.utc).timestamp() * 1000)


def pip_preview_sprite(event):
    if event.get("christmas"):
        return "sprites/pip_holiday_santa_0.png", "Pip in his Santa outfit"
    if event.get("halloween"):
        return "sprites/pip_holiday_witch_0.png", "Pip in his witch outfit"
    if event.get("birthday"):
        return "sprites/pip_holiday_birthday_0.png", "Pip in his party outfit"
    if event.get("valentines"):
        return "sprites/pip_holiday_valentine.png", "Pip wearing a Valentine bow"
    if event.get("ramadan"):
        return "sprites/pip_holiday_ramadan.png", "Pip carrying a Ramadan lantern"
    if event.get("sham"):
        return "sprites/pip_holiday_sham.png", "Pip in a spring pose"
    if event.get("easter"):
        return "sprites/pip_holiday_easter.png", "Pip in a happy Easter pose"
    if event.get("eid") or event.get("eid_adha"):
        return "sprites/pip_holiday_eid.png", "Pip celebrating Eid"
    return "sprites/pip_idle_0.png", "Pip in his idle pose"


def draw_face(scene, event, night=False):
    layout = SCENES[scene]
    current_date = event["date"]
    palette = "night" if night else "day"
    if current_date.weekday() > 4:
        raise ValueError(f"Office preview date must be a weekday: {current_date}")

    parts = [
        f'<div class="face" role="img" aria-label="{escape(SCENES[scene]["label"])} on {escape(event["title"])}">',
    ]
    if scene == "office":
        parts.append(asset("bg/office.png", 0, 0, 466, 466, "Office background"))
    else:
        phase = "night" if night else "day"
        parts.append(asset(f"bg/sky_{phase}.png", 0, 0, 466, 466, f"{phase.title()} sky"))
        if night:
            parts.append(asset("sprites/stars_0.png", 0, 0, 466, 220, "Night stars"))
            phase_index = moon_index(current_date)
            if phase_index:
                mins = 21 * 60
                nm = mins - 1170 if mins >= 1170 else mins + 270
                t = max(0, min(1, nm / 600))
                moon_x = js_round(64 + math.sin(t * math.pi * 0.6) * 28)
                moon_y = js_round(108 - math.sin(t * math.pi) * 20)
                parts.append(asset(f"sprites/moon_{phase_index}.png", moon_x, moon_y, 52, 52, "Calculated moon phase"))
        else:
            # Noon sun position from _getCelestialPos(12, 0, false).
            t = (12 * 60 - 330) / (1170 - 330)
            sun_x = js_round(58 + t * 36)
            sun_y = js_round(112 - math.sin(t * math.pi) * 28)
            parts.append(asset("sprites/sun.png", sun_x, sun_y, 60, 60, "Sun"))
            parts.extend([
                asset("sprites/cloud_lg.png", 318, 94, 84, 32),
                asset("sprites/cloud_md.png", 170, 158, 72, 28),
                asset("sprites/cloud_sm.png", 44, 196, 56, 24),
            ])
        ground = "snow" if event.get("christmas") and scene == "meadow" else scene
        parts.append(asset(f"bg/ground_{ground}_{phase}.png", 0, 266, 466, 200, f"{ground.title()} ground"))
        if scene == "beach":
            parts.append(asset("sprites/wave_0.png", 0, 274, 466, 48, "Shoreline wave frame"))
        if scene == "camp":
            parts.append(asset("sprites/campfire_0.png", 92, 316, 40, 48, "Campfire frame"))
        if scene == "beach" and not event.get("christmas"):
            x, y, width, height = layout["tree"]
            parts.append(asset("sprites/holiday_palm_tree.png", x, y, width, height, "Beach palm tree"))
        if night:
            parts.append(asset("sprites/fireflies_0.png", 0, 256, 466, 200, "Night fireflies"))

    if scene == "office":
        # Shown at one point during the occasional five-second office event.
        parts.append(asset("sprites/paper_plane_0.png", 220, 172, 48, 30, "Paper plane in flight"))

    if event.get("christmas"):
        x, y, width, height = layout["tree"]
        is_beach = scene == "beach"
        tree = "sprites/holiday_palm_tree.png" if is_beach else "sprites/holiday_tree_0.png"
        label = "Christmas beach palm" if is_beach else "Christmas tree"
        parts.append(asset(tree, x, y, width, height, label))
    if event.get("ramadan"):
        x, y, width, height = RAMADAN_LANTERN
        parts.append(asset("sprites/holiday_ramadan_0.png", x, y, width, height, "Ramadan lantern"))
    if event.get("eid"):
        x, y = layout["banner"]
        parts.append(asset("sprites/holiday_eid_banner_0.png", x, y, 240, 48, "Eid bunting"))
    if event.get("eid_adha"):
        x, y, width, height = layout["sheep"]
        parts.append(asset("sprites/eid_sheep_0.png", x, y, width, height, "Eid sheep"))
    parts.extend(holiday_props(event, scene))

    parts.append(draw_date(current_date, palette))
    parts.append(draw_clock(palette, "21:00" if night else "12:00"))
    bone_x, bone_y = (30, 292) if event.get("eid_adha") else (84, 308)
    parts.append(asset("sprites/treat_bone.png", bone_x, bone_y, 42, 18, "Treat bone"))
    parts.append(asset(f"ui/scene_{scene}.png", 219, 398, 28, 28, f"{layout['label']} scene icon"))

    # The holiday idle pose comes from the same sprite sheet as the watch assets.
    dog_sprite, dog_alt = pip_preview_sprite(event)
    parts.append(asset(dog_sprite, 138, 174, 156, 192, dog_alt))
    if event.get("christmas") and dog_sprite == "sprites/pip_idle_0.png":
        parts.append(asset("sprites/hat_santa.png", 175, 192, 72, 36, "Santa hat"))
    elif event.get("birthday") and dog_sprite == "sprites/pip_idle_0.png":
        parts.append(asset("sprites/hat_party.png", 185, 182, 45, 39, "Birthday hat"))
    elif event.get("halloween") and dog_sprite == "sprites/pip_idle_0.png":
        parts.append(asset("sprites/hat_witch.png", 177, 184, 72, 42, "Witch hat"))

    # Full-screen holiday effects follow Pip in the watch's widget stack.
    if event.get("new_year") and scene != "office":
        parts.append(asset("sprites/fireworks_0.png", 0, 0, 466, 360, "New Year fireworks"))
    elif event.get("christmas") and scene != "office":
        parts.append(asset("sprites/snow_0.png", 0, 0, 466, 360, "Falling snow"))
    elif event.get("birthday"):
        parts.append(asset("sprites/confetti_0.png", 0, 0, 466, 360, "Birthday confetti"))

    # The actual currently-installed first photo is used for every mock face.
    parts.append(asset("photos/thumb_0.png", 284, 172, 152, 180, "Installed Polaroid photo"))
    parts.append(asset("ui/gear_icon.png", 100, 46, 24, 24, "Settings gear"))

    # Default HUD slots with illustrative readings (live sensor values vary).
    parts.extend([
        asset(f"font/hud_{palette}_heart.png", 112, 367, 21, 18, "Heart-rate icon"),
        asset(f"font/sm_{palette}_7.png", 140, 368, 15, 15),
        asset(f"font/sm_{palette}_2.png", 157, 368, 15, 15),
        asset(f"font/hud_{palette}_bpm.png", 178, 368, 51, 15, "BPM label"),
        asset(f"font/hud_{palette}_battery.png", 256, 366, 33, 21, "Battery icon"),
        f'<span class="layer battery-fill" aria-hidden="true" style="left:261px;top:371px;width:17px;height:11px;background:{("#ffffff" if night else "#233349")}"></span>',
        asset(f"font/sm_{palette}_8.png", 296, 368, 15, 15),
        asset(f"font/sm_{palette}_4.png", 313, 368, 15, 15),
        asset(f"font/sm_{palette}_pct.png", 330, 368, 15, 15, "Percent"),
    ])
    parts.append("</div>")
    return "\n".join(parts)


def build_event(event, open_by_default=False):
    details_open = " open" if open_by_default else ""
    date_label = event["date"].strftime("%a %b %d, %Y")
    cards = []
    for scene, config in SCENES.items():
        cards.append(
            f'<figure class="face-card"><div class="face-shell">{draw_face(scene, event)}</div>'
            f'<figcaption>{escape(config["label"])}</figcaption></figure>'
        )
    return (
        f'<details class="event"{details_open} id="{escape(event["slug"])}">'
        f'<summary><strong>{escape(event["title"])}</strong> · '
        f'{escape(event["description"])} <span class="sample-date">Sample: {date_label}</span></summary>'
        f'<div class="faces">{"".join(cards)}</div></details>'
    )


def main():
    html = [
        "<!doctype html>",
        '<html lang="en">',
        "<head>",
        '<meta charset="utf-8">',
        '<meta name="viewport" content="width=device-width, initial-scale=1">',
        "<title>Pip Pixel Pet — Real Scene and Holiday Previews</title>",
        "<style>",
        ":root{color-scheme:light dark}",
        "body{font-family:var(--vscode-font-family,system-ui,sans-serif);color:var(--vscode-foreground,CanvasText);line-height:1.45;margin:0;padding:24px}",
        ".page{max-width:1500px;margin:0 auto}",
        "h1{margin:0 0 8px;font-size:1.8rem}",
        ".intro,.note{color:var(--vscode-descriptionForeground,GrayText);max-width:1000px}",
        ".note{font-size:.93rem}",
        ".event{border-top:1px solid var(--vscode-widget-border,currentColor);padding:12px 0}",
        "summary{cursor:pointer;padding:8px 0}",
        ".sample-date{color:var(--vscode-descriptionForeground,GrayText);margin-left:8px}",
        ".faces{display:grid;grid-template-columns:repeat(auto-fit,minmax(245px,1fr));gap:18px;margin:12px 0 20px}",
        ".face-card{margin:0;min-width:0}",
        ".face-shell{width:233px;height:233px;margin:auto;overflow:visible}",
        ".face{position:relative;width:466px;height:466px;overflow:hidden;border-radius:50%;background:#000;transform:scale(.5);transform-origin:top left}",
        ".layer{position:absolute;display:block;object-fit:fill;image-rendering:pixelated}",
        ".battery-fill{background:#233349}",
        "figcaption{text-align:center;margin-top:4px;font-weight:600}",
        ".night-section{border-top:1px solid var(--vscode-widget-border,currentColor);margin-top:24px;padding-top:12px}",
        ".moon-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(100px,1fr));gap:12px;max-width:900px}",
        ".moon-card{margin:0;text-align:center}",
        ".moon-card .layer{position:static;margin:auto}",
        "@media (max-width:560px){body{padding:12px}.faces{grid-template-columns:1fr}.face-shell{margin-left:0}}",
        "</style>",
        "</head>",
        "<body><main class=\"page\">",
        "<h1>Pip Pixel Pet — Real Watch-Face Previews</h1>",
        '<p class="intro">These are assembled from the watch face’s actual scene, Pip, holiday, photo, clock, and HUD PNG assets at their configured 466×466 widget positions. Each holiday opens to four complete face previews: Office, Meadow, Beach, and Night Camp.</p>',
        '<p class="note"><strong>Snapshot assumptions:</strong> normal display, clear daytime at 12:00 in 24-hour format, default HUD with sample 72 BPM and 84% battery, and the installed album’s thumb_0. The selected example date is used for the actual date glyphs; office samples fall on weekdays during office hours. Animated effects show a representative frame. The occasional paper-plane pass is shown in office previews as one possible moment. Your live clock, sensor readings, selected photo, weather, and animation frames can differ.</p>',
        '<p class="note">The event art is not redrawn or approximated: these previews use the same files from <code>assets/466x466-amazfit-active-2-round</code> that the watch-face code references. Christmas and New Year intentionally overlap on the sample date.</p>',
    ]
    for event in EVENTS:
        html.append(build_event(event, event["slug"] in ("christmas", "valentines")))
    night_sample = {"title": "Night scene", "date": date(2026, 12, 25)}
    html.extend([
        '<section class="night-section"><h2>Night scenes</h2>',
        '<p class="note">A second complete set at 21:00 uses the real night sky, stars, fireflies, computed moon sprite, and night-palette clock/HUD. Office is omitted here because its scheduled hours have ended.</p>',
        '<div class="faces">',
    ])
    for scene in ("meadow", "beach", "camp"):
        html.append(
            f'<figure class="face-card"><div class="face-shell">{draw_face(scene, night_sample, night=True)}</div>'
            f'<figcaption>{escape(SCENES[scene]["label"])} · 21:00</figcaption></figure>'
        )
    html.extend([
        '</div></section>',
        '<section><h2>All 16 moon sprites</h2>',
        '<p class="note">The watch selects one of these assets from the current date. They are shown here at native sprite size.</p>',
        '<div class="moon-grid">',
    ])
    phase_names = [
        "New moon", "Waxing crescent", "Waxing crescent", "Waxing crescent",
        "First quarter", "Waxing gibbous", "Waxing gibbous", "Waxing gibbous",
        "Full moon", "Waning gibbous", "Waning gibbous", "Waning gibbous",
        "Last quarter", "Waning crescent", "Waning crescent", "Waning crescent",
    ]
    for phase, name in enumerate(phase_names):
        html.append(
            f'<figure class="moon-card">{asset(f"sprites/moon_{phase}.png", 0, 0, 52, 52, name)}'
            f'<figcaption>{phase:02d} · {escape(name)}</figcaption></figure>'
        )
    html.append('</div></section>')
    html.extend([
        '<p class="note">Outdoor scenes are manually selectable or chosen by AUTO from recognized coastal weather cities. The scheduled Office scene takes priority Monday–Friday, 10:00–18:00 when OFFICE is AUTO; Vacation suppresses it.</p>',
        "</main></body></html>",
    ])
    with open(OUTPUT, "w", encoding="utf-8") as output:
        output.write("\n".join(html))
    face_count = len(EVENTS) * len(SCENES) + 3
    print(f"Generated {OUTPUT} with {face_count} complete watch-face previews.")


if __name__ == "__main__":
    main()
