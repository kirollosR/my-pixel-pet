# Pip Pixel Pet — Amazfit Active 2 (Round) Watch Face

A cozy, retro **pixel-art virtual pet** watch face for the **Amazfit Active 2 (Round)** (466×466 AMOLED, Zepp OS 4.x, `configVersion: "v3"`).

Meet **Pip** — a chubby black curly-haired dog (Poodle / Doodle style) with charcoal curl highlights, floppy curly ears, a warm brown muzzle, glossy dark eyes, a pink tongue, and a red-and-black mesh harness. He lives in a layered animated landscape that follows Cairo's sun and lunar phases, automatically switches between coastal beaches and meadow, shows a scheduled weekday office scene, reacts to your taps and heart rate, decorates each scene for holidays, and has a wake-cycling Polaroid photo album and in-face settings.

For complete, image-based scene and holiday combinations built from the watch assets, open [SCENE_HOLIDAY_WATCHFACE_PREVIEWS.html](SCENE_HOLIDAY_WATCHFACE_PREVIEWS.html). Regenerate it with `python3 scripts/generate_scene_visual_catalog.py`. The [written scene and holiday guide](SCENE_AND_HOLIDAY_GUIDE.md) explains scheduling and visual rules.

---

## What It Can Do

### 1. Pip, the Interactive Virtual Pet

| State | Trigger | What you see |
| --- | --- | --- |
| **Idle** | Default | 4-frame breathing bounce, wagging curly tail, and an occasional blink |
| **Poke** | Tap Pip | Joyful jump with perked ears + a contextual mood speech bubble, 3 seconds |
| **Feed** | Tap the bone | A bone arcs up from the meadow into Pip's mouth, gets clamped between his lips, is chewed with flying crumbs (shrinking as he eats), and ends in a happy gulp + floating heart; 4 seconds, feeding time saved |
| **Play Fetch** | Tap empty grass left or right of Pip | Pixel tennis ball arcs and bounces across the horizon; Pip dashes/hops after it, grabs it in his mouth, and trots happily back to center; ~4.8 seconds |
| **Belly Rub / Petting** | Long-press (≥ 600 ms) or double-tap Pip | Pip flops onto his back, closes his eyes happily, kicks a back leg in a 4-frame loop, and 3 pixel hearts float upward; ~3.5 seconds |
| **Trick / Spin** | Tap the paw icon or triple-tap Pip | Quick 4-frame happy spin / hop-and-wave-paw with sparkles; ~1.8 seconds |
| **Nap on Demand / Play Dead** | Tap the moon icon (bottom-left) | Dramatic flop onto his side with `X` eyes, limp tongue, and a tiny sweat drop, then hops back up; ~4 seconds |
| **Mood Speech Bubbles** | Tap Pip, tap the bone, long-press / double-tap Pip, triple-tap Pip | Contextual pixel bubble above Pip's head (~1.5–2.2 s). Phrase pool is picked by state: sleeping → `Zzz...`; low battery (< 20%, not charging) → `Tired...`; HR ≥ 110 BPM → `Zoomies!` / `Run!`; otherwise `Woof!`, `Walk?`, `Pet me!`, `Treat?`. Long-press / double-tap always shows `Pet me!`; triple-tap always shows `Woof!` |
| **Excited** | Heart rate ≥ 110 BPM | Panting bounce, `^w^` eyes, longer tongue, sparkles, vigorous tail wag (3 frames); drops back below 105 BPM |
| **Sleeping** | 23:00–06:59 | Curled-up breathing Pip, alternating rising `Zzz` and dreaming thought bubble (bone / little sheep), cozy dim overlay, treat bone hidden |
| **AOD outline** | Always-On Display | Static dim grey outline of sleeping Pip |

The main animation loop uses **300 ms** while idle and **200 ms** for most reactions; feeding uses **120 ms** for its 10-frame cycle. Fetch adds a temporary **100 ms Pip-only render loop** so the ball and Pip move more smoothly without speeding up the scenery.

**How to trigger each mood bubble** (appears at `y ≈ 160–200`, centered above Pip's head, between the clock and Pip):

| Gesture | Bubble shown |
| --- | --- |
| Short tap **Pip** | Random mood pick: `Woof!`, `Walk?`, `Pet me!`, or `Treat?` (or the state-based `Zzz...` / `Tired...` / `Zoomies!` / `Run!` below) |
| Tap the **treat bone** (left of Pip) | Same mood pick as tapping Pip, plus the heart bubble during feeding |
| **Long-press Pip** (≥ 600 ms) or **double-tap Pip** within 320 ms | Always `Pet me!` |
| **Triple-tap Pip** within 320 ms | Always `Woof!` |
| Tap Pip or the bone during **sleeping hours (23:00–06:59)** | `Zzz...` (no poke/feed reaction while asleep) |
| Tap Pip or the bone while **battery < 20% and not charging** | `Tired...` |
| Tap Pip or the bone while **heart rate ≥ 110 BPM** | `Zoomies!` or `Run!` |

> The sensor-driven phrases (`Tired...`, `Zoomies!`, `Run!`, `Zzz...`) are **not shown automatically** — the sensors change Pip's pose and select which phrase pool the next tap uses. Bubbles are hidden while the photo viewer or settings overlay is open, and taps on the rightmost ~10 px of Pip's hit zone may open the photo viewer instead when the album is enabled in settings.

### 2. Tap Zones (invisible hit areas + gear)

| Tap | Hit zone (`x, y, w, h`) | Action |
| --- | --- | --- |
| **Pip** | `138, 174, 156, 192` | Short tap = poke; double-tap or long-press = belly rub; triple-tap = trick |
| **Treat bone** (left of Pip, `84, 308, 42×18`) | `68, 296, 72, 48` | Feed reaction |
| **Grass left of Pip** | `62, 250, 68, 44` | Play Fetch (ball tossed left) |
| **Grass right of Pip** | `292, 336, 62, 28` | Play Fetch (ball tossed right) |
| **Scene icon** (round button, bottom-center `219, 398, 28×28`) | `206, 390, 54, 48` | Cycle Meadow → Beach → Camp |
| **Polaroid card** (only while album is enabled in settings) | `284, 172, 152, 180` | Open the tap-to-enlarge photo viewer |
| **Gear** (`ui/gear_icon.png`, `100, 46, 24×24`) | `90, 38, 44, 40` | Open the in-face settings overlay |

The Polaroid album also advances automatically once per screen wake (see below). Enable or hide it from the **MINI ALBUM** row in settings. While the **photo viewer** or **settings overlay** is open, every base tap zone (Pip, bone, fetch grass, nap, trick, scene, album, gear) is blocked. Note the album card's hit zone overlaps Pip's rightmost ~10 px and the top strip of the right fetch zone (`292–354, 336–352`).

### 3. Dynamic Cairo Sky & Day/Night Cycle

Solar times are computed from a lightweight NOAA equation for **Cairo, Egypt (30.0444°N, 31.2357°E)** with automatic UTC+2 / UTC+3 (May–October) handling and a safe 06:00 / 18:00 fallback.

| Phase | Approximate window | Visuals |
| --- | --- | --- |
| `sunrise` | ~40 min before sunrise to ~95 min after | Sunrise gradient, arcing sun, drifting clouds |
| `day` | Late morning to late afternoon | Bright blue gradient, sun, 3 parallax drifting clouds (`+2`, `+3`, `+4` px/tick with wrap-around) |
| `sunset` | ~50 min before sunset to ~60 min after | Warm sunset gradient, arcing sun, clouds |
| `night` | Evening to early morning | Deep navy gradient, crescent moon, 3-frame twinkling stars, 3-frame fireflies |

- Typography switches automatically to match the sky: **navy `#233349`** by day, **warm cream `#FFF0D6`** at sunrise, **peach-cream `#FFE8C2`** at sunset (so the date and clock stay legible against the deep indigo/plum dusk sky), and **white `#FFFFFF`** at night. The bottom HUD sits over the ground layer, so on bright golden beach sand during sunrise/sunset it stays navy for contrast.
- The sun/moon follows an arcing path across the upper half of the dial (sun 60×60, moon 52×52).
- The moon sprite changes through 16 calculated lunar phases.
- On Christmas, the Meadow ground turns snowy.

### 4. Scheduled Office Scene & Three Outdoor Scenes

Tap the small circular horizon icon at the **bottom center**, just below the status bar (clear of the Christmas tree), to cycle and persist a manual outdoor-scene choice:

- **Meadow** — rolling grass with pixel flowers.
- **Beach** — sea, sand, a palm tree, and 3-frame animated shoreline foam/waves.
- **Camp** — pine hills, cozy campfire logs, lantern post, and a 2-frame flickering flame.
- **Office** — a warm desk scene that appears automatically Monday–Friday, **10:00 AM–6:00 PM**, using the watch's local time.

The **SCENE** setting also has **AUTO** (the default): it chooses Beach for recognized coastal weather locations and Meadow elsewhere; the scheduled office always takes priority during office hours. Choose Meadow, Beach, or Night Camp to override automatic beach selection. **Settings → OFFICE** controls the weekday schedule: set it to **VACATION** before a day off or holiday to keep the outdoor scene showing, then switch it back to **AUTO** when you return. Vacation mode stays off until changed. Your chosen outdoor scene is preserved underneath the scheduled office scene. Occasional paper planes cross the office, and Christmas places the tree on the office shelf or decorates the selected outdoor scene.

### 5. Wake-Cycling Tilted Polaroid Album & Tap-to-Enlarge Viewer

- Displays **any number** of your own photos inside a +6° tilted cream Polaroid card with a navy outline, soft drop shadow, and a tilted washi tape strip at the top. The Polaroid is shown on its own, without an extra board or scene frame.
- **Crisp two-resolution pipeline:** each photo is center-cropped and saved as a **300×300** master (`photos/photo_N.png`) for the enlarged viewer, then smoothly downsampled and composited into a **152×180** tilted thumbnail (`photos/thumb_N.png`) for the small watch-face card. The watch face only shows the thumbnail in its resting state, so the small Polaroid stays sharp without stretching a tiny bitmap.
- Placed at **`x: 284, y: 172, w: 152, h: 180`** — the visible card sits comfortably inside the round bezel with ~12 px clearance from Pip, 17 px below the clock, and 24 px above the HUD.
- Advances **strictly once per screen wake** (via `WIDGET_DELEGATE.resume_call` + `onResume`, with a 500 ms debounce), wraps around, and persists the current index in `LocalStorage`.
- Hidden completely on AOD to prevent burn-in.

**Tap-to-enlarge photo viewer**

- Tap the small Polaroid card (only when the album is enabled in settings) to open a full-screen dimmed backdrop (`#000000`, alpha `204` ≈ 80%) with the **300×300 master photo** centered at `x: 83, y: 65` inside a rounded retro Polaroid card (`ui/zoom_frame.png`, `332×368` at `x: 67, y: 49`) with a wide chin and washi tape.
- **Close:** tap the photo, the card/frame, anywhere on the dark backdrop, or the red `×` badge at the top-right (`352, 42, 28×28`). Also closes automatically on `onPause()` / screen sleep and on wake.
- **Browse:** the optional subtle `<` / `>` edge zones (`44×76` at `y: 196`, left `x: 34`, right `x: 388`) step to the previous/next photo, wrap around, persist the index to `LocalStorage` (`pip_photo_index`), and update both the enlarged master and the small thumbnail.
- While open, all taps to Pip, bone, grass/fetch, nap, trick, scene, gear, and album are blocked; the viewer is `show_level.ONLY_NORMAL`, so AOD is untouched.
- The **scene-cycle corner icon** and gear remain hidden/out of reach until the viewer closes.

### 6. Clock, Date & Configurable Status HUD

- **Date row:** `"WED • DEC 09"` centered at the top (`y: 70` normal / `y: 92` AOD), 12 pixel-glyph slots.
- **Clock:** big blocky 6×7 pixel digits (`y: 108` normal / `y: 128` AOD), centered. Follows the device's **12h / 24h setting** (`getTimeFormat()`, with sensor fallback); 12h mode shows a small `AM` / `PM` label.
- **Bottom status bar** has two configurable slots (choose them in the settings overlay, tap the gear):
  - **Left slot:** `Heart Rate` (default), `Steps`, `Calories`, `Stress`, or `SpO2`.
  - **Right slot:** `Battery` (default), `Weather`, `2nd TZ (Montreal)`, or `Pip Happiness`.
- **Default widgets:** Heart Rate keeps the original heart icon + up to 3 digits + `BPM`; Battery keeps the shell icon + fill bar + digits + `%`. Bar color changes: **red ≤ 15%**, **amber ≤ 30%**, otherwise the active palette color.
- **Selectable stats:** each option shows its own tiny pixel icon (`ui/stat_<palette>_<icon>.png`, 21×18), up to 5 pixel digits + a compact suffix label (`BPM`, `STP`, `KCAL`, `STR`, `O2%`, `%`, `C`, `MTL`, `HAP`). Every value falls back to `--` when its sensor/reading is unavailable. All sprites and label dimensions are palette-matched (day / night / sunrise / sunset) from `watchface/settings_manifest.js`, so nothing is stretched.
- **Value details:**
  - `Steps` — daily steps (`Step.getCurrent()`), label `STP`.
  - `Calories` — active kcal (`Calorie.getCurrent()`), label `KCAL`.
  - `Stress` — 1–100 stress reading (`Stress.getCurrent().value`), label `STR`.
  - `SpO2` — blood-oxygen percentage (`BloodOxygen.getCurrent().value`), label `O2%`.
  - `Weather` — current temperature in °C (`Weather.getForecast()`/`getCurrent()`; falls back to the average of today's high/low), label `C`; negative temperatures use the `-` glyph.
  - `2nd TZ (Montreal)` — current Montreal time computed from UTC plus US/Canada DST rules, respecting the watch's **12h/24h** setting (e.g. `9:41` or `21:41`), label `MTL`; recomputed every minute.
  - `Pip Happiness` — live 0–100% score derived from how recently Pip was fed, pokes/pets, steps, and low-battery penalty; label `HAP` (value shown as e.g. `86%`).
- Sensor values update on change without restarting the animation loop.

### 6b. In-Face Settings Overlay (Gear)

- Tap the small pixel **gear** at the top-left (`100, 46, 24×24`) to open the settings overlay: a `#000000` backdrop at alpha `217` (~85%) with a centered retro dark-navy panel (`ui/settings/panel.png`, `340×300` at `x: 63, y: 83`), gold/cream pixel border, `SETTINGS` title and five tappable rows.
- **Tap a row to cycle its value** (each change is saved immediately to `LocalStorage` and applied live):
  1. **LEFT SLOT** — Heart Rate → Steps → Calories → Stress → SpO2
  2. **RIGHT SLOT** — Battery → Weather → 2nd TZ (Montreal) → Pip Happiness
  3. **MINI ALBUM** — ON / OFF
  4. **SCENE** — Auto → Meadow → Beach → Night Camp
  5. **OFFICE** — AUTO / VACATION (weekday schedule: Mon–Fri, 10:00 AM–6:00 PM)
- The mini album's ON/OFF setting is available only in the **MINI ALBUM** row; there is no separate on-face toggle.
- Each row shows a gold chevron; a coral **`X CLOSE`** button (`143, 344, 180×30`) closes the overlay (tapping the panel/backdrop does nothing else). It also auto-closes on `onPause()` / AOD and on wake.
- **Tap blocking:** while open, the backdrop and panel swallow taps so nothing reaches Pip, the bone, fetch grass, nap/trick icons, scene button, Polaroid card, or gear underneath.
- **Sensor hygiene:** `HeartRate`, `Battery`, `Step`, and `Weather` stay subscribed because they power existing Pip behaviors (excited state, droopy/charge, step milestones, outfits). `Calorie`, `Stress`, and `BloodOxygen` are instantiated and subscribed **only while selected** in a slot, then unsubscribed as soon as they are no longer displayed. Missing/0 readings show `--` instead of bogus numbers.
- **AOD:** every gear/settings/photo-viewer widget is created with `show_level.ONLY_NORMAL`; AOD remains exactly the pure-black dim date/clock/sleeping-Pip layout.

### 7. Sensor-Driven Reactions & Idle Micro-Actions

| Reaction | Source / Trigger | What you see |
| --- | --- | --- |
| **Step Goal Dance** | `Step.getCurrent()` / `getTarget()` (`data:user.hd.step`) | At 50%, 75%, 100%, 125%, 150% of your daily goal (or 2500/5000/7500/10000/15000 steps if no target), Pip bounces with sparkles and pixel confetti falls for ~4.2 s; each milestone celebrates **once per day** via `LocalStorage` |
| **Low Battery (< 20%)** | `Battery.getCurrent()` | Droopy sleepy idle + tiny red low-battery icon beside Pip + `Tired...` mood bubble |
| **Charging** | `Battery` status probe or rising percentage | Tiny sparkling lightning bolt above Pip + energized happy idle (45 s hold after a rising reading) |
| **Weather Outfits** | `Weather.getForecast()` (with safe fallbacks) | Sunny/hot → pixel sunglasses; rainy → tiny red umbrella + pixel rain streaks; cold/snowy → cozy scarf + subtle shiver bounce |
| **Morning Stretch** | First wake between **07:00–08:29** | 3-frame big stretch & yawn before settling into normal idle (once per day) |
| **Butterfly Chase** | Every ~45–60 s when idle | 2-frame butterfly flutters across the screen; Pip's eyes follow it and he hops toward it |
| **Head Tilt / Ear Scratch / Sneeze** | Random short idle bursts | 2–3 frame micro-animations sprinkled between blink cycles |

**State priority (highest → lowest):**
`Sleep` → `Poke / Fetch / Belly Rub / Feed / Trick / Play Dead` → `Step Goal Celebration` → `High HR (≥ 110 BPM)` → `Low Battery / Charging` → `Morning Stretch` → `Random Idle Micro-Actions` → `Normal Idle`.

Sensor subscriptions are managed through a small registry: the core sensors (`HeartRate`, `Battery`, `Step`, `Weather`) stay active for Pip's existing behaviors, while the display-only stats (`Calorie`, `Stress`, `BloodOxygen`) are created and subscribed only when chosen in a HUD slot and released when deselected. `Time` drives the per-minute refresh, and every subscription is released in `onDestroy()`. Scene timing uses the main `setInterval`; fetch briefly adds a Pip-only render interval. Both intervals stop on pause/destroy, with no stacking `setTimeout` chains except the long-press gesture timer.

### 8. Holidays & Special Dates

| Occasion | Default dates | Effects |
| --- | --- | --- |
| **Christmas / Winter** | Dec 15 – Jan 7 | Santa Pip, decorated tree or beach palm, small presents, snowy meadow ground, 3-frame falling snow |
| **Ramadan** | Configurable per year (2026: Feb 18 – Mar 19; 2027: Feb 8 – Mar 9; 2028: Jan 28 – Feb 26) | Small swaying fanous beside the clock, Pip’s lantern, and a ground-level dates-and-drink tray |
| **Eid al-Fitr** | Configurable per year (2026: Mar 20–22; 2027: Mar 10–12; 2028: Feb 27–29) | Colorful bunting banner |
| **Eid al-Adha** | Configurable per year (2026: May 27–30; 2027: May 16–19; 2028: May 5–8) | Bunting banner + larger ground-level wandering sheep |
| **Birthday** | Nov 20 (configurable, multiple dates supported) | Party Pip, cupcake, and 3-frame falling confetti |
| **New Year** | Dec 31 – Jan 1 | Scene-aware celebratory fireworks |
| **Valentine's Day** | Feb 14 | Floating hearts and a scene-placed gift |
| **Mother's Day** | Mar 21 | Grounded bouquet decor |
| **Easter / Sham El Nessim** | Calculated annually | Ground-level patterned eggs and basket; Sham El Nessim adds green onion |
| **Halloween** | Oct 31 | Witch Pip, a bat, pumpkin, and cauldron |
| **Egyptian national days** | Jan 25, Apr 25, Jun 30, Jul 23, Oct 6 | Small Egyptian flags planted at the foreground ground line |

Holiday props and dressed Pip idle poses come from the supplied 9×7 holiday sprite sheet. Holiday Pip sprites retain their original cell margins so outfits and props do not enlarge Pip relative to his regular idle poses. Holiday outfits appear during normal idle animation; Pip's interaction and sleep animations continue to take priority. Items use scene-specific anchors so they decorate rather than cover the photo, clock, or HUD. Lunar holiday ranges are year-specific because they shift ~10–11 days each year.

### 9. Pure-Black AOD (Always-On Display)

- Pure `#000000` AMOLED background.
- Dim date, clock, AM/PM, and sleeping-Pip outline (`x: 155, y: 208, 156×192`).
- **All** animated layers, holiday props, HUD, photo album, gear, photo viewer, and settings overlay are hidden on AOD to minimize burn-in and power draw. Every new interactive widget uses `show_level.ONLY_NORMAL`; the AOD layout is unchanged.
- Any open overlay is also force-closed on `onPause()` / screen sleep and on wake, so it can never appear over AOD.

### 10. Battery-Friendly & Stateful

- Main scene animation `setInterval` (300 ms idle / 200 ms reactions / 120 ms feed), plus a temporary 100 ms Pip-only render interval during fetch; both stop on screen sleep and restart as needed on wake.
- Persisted via `LocalStorage` (`device:os.local_storage`): photo index (`pip_photo_index`), scene index/mode (`pip_scene_index`, `pip_scene_mode`), office auto/vacation mode (`pip_office_on`), last fed timestamp (`pip_last_fed_ts`), step milestone day/index (`pip_step_day`, `pip_step_milestone`), morning stretch day (`pip_stretch_day`), left HUD stat (`pip_left_stat`), right HUD stat (`pip_right_stat`), and album visibility (`pip_album_on`).
- Core sensors (`HeartRate`, `Battery`, `Step`, `Weather`) and `Time` are registered on build; optional stat sensors (`Calorie`, `Stress`, `BloodOxygen`) are registered only while displayed; everything is released on destroy.

---

## Options & Customization

All main options live at the top of **`watchface/index.js`**:

| Option | Default | What it controls |
| --- | --- | --- |
| `SCENES` | `['meadow', 'beach', 'camp']` | Scenes cycled by the scene button (order & count) |
| `ALBUM_X`, `ALBUM_Y`, `ALBUM_W`, `ALBUM_H` | `284, 172, 152, 180` | Polaroid album position and size (must match the generated PNG size) |
| `ZOOM_FRAME_X/Y/W/H`, `ZOOM_PHOTO_X/Y/W/H` | `67, 49, 332, 368`, `83, 65, 300, 300` | Tap-to-enlarge viewer card & 300×300 master photo placement |
| `ZOOM_BACKDROP_ALPHA`, `SETTINGS_BACKDROP_ALPHA` | `204`, `217` | Dimming alpha (0–255) behind the photo viewer / settings overlay (~80% / ~85% black) |
| `GEAR_X/Y` | `100, 46` | Top-left settings gear position |
| `LEFT_STAT_OPTIONS`, `RIGHT_STAT_OPTIONS` | `['hr','steps','calories','stress','spo2']`, `['battery','weather','tz_mtl','happiness']` | Order of values cycled by the settings rows |
| `IDLE_TICK_MS` | `300` | Idle animation frame interval (higher = less battery) |
| `REACTION_TICK_MS` | `200` | Reaction animation frame interval |
| `FEED_TICK_MS` | `120` | Feed animation frame interval (smooth 10-frame toss/chew/gulp) |
| `FETCH_RENDER_MS` | `100` | Temporary Pip-only render interval while fetching the ball |
| `EAT_FRAMES` | `10` | Number of `pip_eat_*.png` frames in the feed cycle |
| `LONG_PRESS_MS`, `TAP_CHAIN_MS` | `600`, `320` | Belly-rub long-press duration and double/triple-tap window |
| `LOW_BATTERY_PCT` | `20` | Battery percentage below which Pip gets droopy |
| `CHARGE_HOLD_MS` | `45000` | How long rising battery keeps the charging state active |
| `HR_EXCITED_ON` | `110` | BPM threshold to switch Pip to excited |
| `HR_EXCITED_OFF` | `105` | Hysteresis threshold to return to idle |
| `STRETCH_START_HOUR`, `STRETCH_END_HOUR`, `STRETCH_END_MINUTE` | `7`, `8`, `30` | Morning stretch window (07:00–08:29) |
| `STEP_MILESTONE_RATIOS` | `[0.5, 0.75, 1, 1.25, 1.5]` | Step goal fractions that trigger the celebration dance |
| `STEP_ABSOLUTE_MILESTONES` | `[2500, 5000, 7500, 10000, 15000]` | Fallback step thresholds when no target is set |
| `MICRO_MIN_MS`, `MICRO_MAX_MS` | `45000`, `60000` | Butterfly chase interval range |
| `CAIRO_LAT`, `CAIRO_LNG` | `30.0444`, `31.2357` | Solar coordinates for sunrise/sunset phase calculation |
| `SLEEP_START_HOUR` | `23` | Sleep mode start hour |
| `SLEEP_END_HOUR` | `7` | Sleep mode end hour (exclusive) |
| `RAMADAN_RANGES` | 2026–2028 entries | `{ year, sm, sd, em, ed }` date ranges for Ramadan |
| `EID_FITR_RANGES` | 2026–2028 entries | Date ranges for Eid al-Fitr |
| `EID_ADHA_RANGES` | 2026–2028 entries | Date ranges for Eid al-Adha |
| `BIRTHDAY_DATES` | `[{ m: 11, d: 20 }]` | One or more `{ m, d }` birthday dates |
| `STORE_PHOTO_IDX` | `'pip_photo_index'` | LocalStorage key for the current photo |
| `STORE_SCENE_IDX` | `'pip_scene_index'` | LocalStorage key for the current scene |
| `STORE_LAST_FED` | `'pip_last_fed_ts'` | LocalStorage key for the last feed timestamp |
| `STORE_STEP_DAY`, `STORE_STEP_MILESTONE` | `'pip_step_day'`, `'pip_step_milestone'` | LocalStorage keys for once-per-day step celebrations |
| `STORE_STRETCH_DAY` | `'pip_stretch_day'` | LocalStorage key for the once-per-day morning stretch |
| `STORE_LEFT_STAT`, `STORE_RIGHT_STAT` | `'pip_left_stat'`, `'pip_right_stat'` | LocalStorage keys for the chosen HUD stats |
| `STORE_ALBUM_ON` | `'pip_album_on'` | LocalStorage key for the mini-album setting (`'1'` / `'0'`) |
| `STORE_OFFICE_ON` | `'pip_office_on'` | LocalStorage key for scheduled office mode (`'1'` = auto, `'0'` = vacation) |

Polaroid frame geometry lives in **`scripts/polaroid_helper.py`**:

| Constant | Value | Meaning |
| --- | --- | --- |
| `POLAROID_W`, `POLAROID_H` | `152`, `180` | Output thumbnail PNG size (also checked by `verify_assets.py`) |
| `PHOTO_MASTER_SIZE` | `300` | Crisp square master saved as `photos/photo_N.png` for the enlarged viewer; the `152×180` thumbnail is downsampled from it |
| `PHOTO_INNER` | `104` | Square photo window inside the tilted Polaroid thumbnail |
| `TILT_DEG` | `6.0` | Polaroid tilt angle |
| `CARD_W`, `CARD_H` | `120.0`, `143.0` | Unrotated card size |
| `CARD_MARGIN` | `8.0` | Top/left/right photo border (bottom chin is wider) |
| `OUTER_BORDER`, `PHOTO_BORDER` | `3.0`, `2.0` | Navy outline thickness |
| `SHADOW_DX`, `SHADOW_DY` | `6.0`, `7.0` | Drop shadow offset |

If you resize the Polaroid frame, update `ALBUM_X/Y/W/H` in **both** `watchface/index.js` and `scripts/generate_assets.py` (they are kept in sync manually), then re-run `python3 scripts/add_photos.py` and `python3 scripts/verify_assets.py`.

App-level settings in **`app.json`**: `appId: 1084921`, `appType: "watchface"`, `configVersion: "v3"`, API `3.0.0` compatible / `4.0.0` target, `lockscreen: 1`, `editable: 0`, permissions `data:user.hd.heart_rate`, `data:user.hd.step`, `data:user.hd.calorie`, `data:user.hd.stress`, `data:user.hd.spo2`, and `device:os.local_storage`, targeting 8 `active-2-round` device sources with `designWidth: 466`.

Contextual speech bubble phrases and PNG sizes are generated into **`watchface/speech_manifest.js`** from `SPEECH_PHRASES` in `scripts/generate_assets.py`.

---

## Photos & Asset Scripts

### Add / Replace Your Polaroid Photos

1. Drop any number of `.jpg`, `.jpeg`, `.png`, `.heic`, `.webp`, or `.bmp` files into **`my_photos/`**.
2. Run:
   ```bash
   python3 scripts/add_photos.py
   ```
3. Each photo is center-cropped to a square and saved at **300×300** as `assets/466x466-amazfit-active-2-round/photos/photo_0.png` … `photo_N.png` (the crisp master used by the tap-to-enlarge viewer). A downsampled +6° tilted Polaroid thumbnail is saved alongside it as `thumb_0.png` … `thumb_N.png` (**152×180**) for the small watch-face card. `watchface/photo_manifest.js` is regenerated with `PHOTO_COUNT` so the watch cycles all of them.

> **Heads-up:** running `scripts/generate_assets.py` **without** `--keep-photos` regenerates the built-in sample photos and resets `PHOTO_COUNT`. To regenerate all Pip poses, props, UI overlays, and speech bubbles while preserving your Polaroid album, run `python3 scripts/generate_assets.py --keep-photos`.

### Available Commands

| Command | What it does |
| --- | --- |
| `npm run generate:assets` | Regenerate all pixel-art PNGs (skies, grounds, Pip poses, props, speech bubbles, fonts, UI overlays/settings panel/stat icons, sample photo masters & thumbs, preview/icon, `settings_manifest.js`) — pure Python stdlib, no `pip install` |
| `python3 scripts/generate_assets.py --keep-photos` | Regenerate sprites/props/UI overlays/settings manifest/preview while keeping your existing Polaroid photos and `photo_manifest.js` |
| `python3 scripts/import_dog_spritesheet.py scripts/dog_spritesheet_source.png` | Slice the 9×7 dog sheet, remove its green background, and write all 63 Pip sprites |
| `python3 scripts/add_photos.py` | Build 300×300 master photos + 152×180 tilted Polaroid thumbnails from `my_photos/` and update `photo_manifest.js` |
| `npm run verify:assets` | Validate PNG magic/dimensions (masters, thumbs, overlay UI, stat icons/labels, fonts), manifests, and `app.json` |
| `npm run dev` | Launch the Zepp OS simulator (`zeus dev`) |
| `npm run preview` | Sideload wirelessly to your watch (`zeus preview`) |
| `npm run build` | Produce a `.zab` package (`zeus build`) |

---

When `scripts/dog_spritesheet_source.png` is present, `generate_assets.py` automatically reimports its dog poses after generating the other sprites.

## Build, Preview & Sideload with Zeus CLI

1. **Install Zepp OS Zeus CLI** (once globally):
   ```bash
   npm install -g @zeppos/zeus-cli
   ```
2. **Log in to your Zepp developer account**:
   ```bash
   zeus login
   ```
3. **Run in the Zepp OS Simulator (`zeus dev`)**:
   ```bash
   zeus dev
   ```
   Choose **Amazfit Active 2 (Round)** when prompted.
4. **Sideload to your real Amazfit Active 2 (Round) (`zeus preview`)**:
   - On your phone, open **Zepp app** → **Profile** → **Settings** → **About** → tap the **Zepp logo 7 times** to enable Developer Mode.
   - Go to **Profile** → **My Devices** → **Amazfit Active 2** → **Developer Mode** → **Scan QR Code**.
   - Run `zeus preview`, select **Amazfit Active 2 (Round)**, and scan the printed QR code.
5. **Production package (`.zab`)**:
   ```bash
   zeus build
   ```

---

## Project Structure

```text
my-pixel-pet/
├── app.json                                  # Zepp OS v3 manifest (Active 2 Round, 466px)
├── app.js                                    # Minimal Zepp OS App entry
├── package.json                              # Helper scripts
├── watchface/
│   ├── index.js                              # Watch face UI, overlays, HUD slots, sensors, state machine, holidays, AOD
│   ├── photo_manifest.js                     # Auto-generated PHOTO_COUNT
│   ├── speech_manifest.js                    # Auto-generated contextual speech bubbles (BUBBLES)
│   └── settings_manifest.js                  # Auto-generated exact sizes for settings labels/values & stat labels
├── scripts/
│   ├── generate_assets.py                    # Pure-Python pixel-art PNG generator (zero pip deps)
│   ├── add_photos.py                         # Builds 300×300 masters + 152×180 tilted thumbs from my_photos/
│   ├── polaroid_helper.py                    # Shared Polaroid frame geometry & compositor
│   └── verify_assets.py                      # Validates PNG magic, dimensions & app.json
├── my_photos/                                # Drop your own photos here
├── dist/                                     # Built .zab packages
└── assets/
    └── 466x466-amazfit-active-2-round/
        ├── icon.png                          # 314×314 watch face preview icon
        ├── preview_466.png                   # Full 466×466 circular preview render
        ├── bg/                               # 4 skies + 16 grounds (4 scenes × 4 phases)
        ├── font/                             # Blocky pixel clock & 5×5 bitmap glyphs (incl. colon)
        ├── photos/
        │   ├── photo_0.png .. photo_N.png    # 300×300 crisp masters for the enlarged viewer
        │   └── thumb_0.png .. thumb_N.png    # 152×180 tilted Polaroid thumbnails for the small card
        ├── sprites/                          # Pip poses, fetch/belly/trick/celebrate/micro frames,
        │                                     #   tennis ball, butterfly, hearts, outfits, weather,
        │                                     #   speech bubbles, sun/moon, clouds, stars, holidays, FX
        └── ui/                               # Gear, zoom frame/close/nav, nap & paw, scene icons,
                                              #   palette stat icons & labels, settings/ panel/close/chevron/labels/values
```
