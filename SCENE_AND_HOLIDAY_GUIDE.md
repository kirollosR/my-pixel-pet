# Pip Pixel Pet — Scene and Holiday Visual Guide

For actual complete face previews composed from the watch’s PNG assets, open [SCENE_HOLIDAY_WATCHFACE_PREVIEWS.html](SCENE_HOLIDAY_WATCHFACE_PREVIEWS.html). This page is the written companion with scene rules, dates, settings, and holiday-overlap details.

## Scene selection

| Choice | What appears |
| --- | --- |
| **AUTO** | During enabled office hours, the office takes priority. Otherwise, a recognized coastal weather city selects Beach; other or unavailable cities select Meadow. |
| **Meadow** | Green meadow with flowers. Christmas adds a snowy ground layer. |
| **Beach** | Sea, sand, a palm tree, and animated shoreline waves. |
| **Night Camp** | Pine hills and a flickering campfire. |
| **Office** | Appears automatically Monday–Friday, 10:00–17:59 local time when **Settings → OFFICE** is set to **AUTO**. A paper plane occasionally crosses the scene. |

The SCENE setting and the scene button select the outdoor scene beneath the office schedule. Set OFFICE to **VACATION** to suppress the office scene; that choice persists until changed. In AUTO, coastal matches include locations such as Alexandria, Hurghada, Sharm, Dahab, Marsa Alam, El Alamein, and the North Coast. Other locations use Meadow.

## Holiday combinations by scene

| Occasion and dates | Office | Meadow | Beach | Night Camp |
| --- | --- | --- | --- | --- |
| **Christmas / winter** — Dec 15–Jan 7 | Decorated tree and presents sit on the office shelf; Pip wears a Santa outfit. The office stays snow-free. | Snowy ground, decorated tree, Santa Pip, and falling snow. | A decorated palm replaces the pine tree; Santa Pip and falling snow remain. | Camp background, decorated tree, Santa Pip, and falling snow. |
| **New Year** — Dec 31 and Jan 1 | These dates overlap Christmas: tree and Santa Pip remain; fireworks are suppressed in the office. | Fireworks, Christmas tree, and snowy ground. Fireworks replace the falling-snow overlay. | Fireworks and decorated palm over the beach scene. | Fireworks and Christmas tree over the camp scene. |
| **Valentine’s Day** — Feb 14 | Pip wears a red bow; floating hearts and a small gift decorate the desk. | Bow-wearing Pip, floating hearts, and a gift sit in the meadow foreground. | Hearts and a gift decorate the sand beside the palm. | Hearts and a gift sit beside the campfire. |
| **Ramadan** — configured dates for 2026–2028 | A small fanous hangs beside the clock; Pip carries another lantern, and an iftar tray sits on the floor. | The fanous hangs beside the clock, with the dates-and-drink tray on the meadow ground. | The fanous hangs beside the clock, with the iftar tray on the sand. | The fanous hangs beside the clock, with the iftar tray near the campfire. |
| **Eid al-Fitr** — configured dates for 2026–2028 | Festive bunting spans the upper office wall. | Bunting appears across the upper meadow. | Bunting appears above the shoreline. | Bunting appears above the camp scene. |
| **Eid al-Adha** — configured dates for 2026–2028 | Bunting plus a larger sheep on the floor, clear of the treat bone. | Bunting plus a larger sheep on the grass, clear of the treat bone. | Bunting plus a larger sheep on the sand, clear of the treat bone. | Bunting plus a larger sheep near the camp ground, clear of the treat bone. |
| **Birthday** — Nov 20 by default | Party Pip and a cupcake decorate the office; confetti falls. | Party Pip, cupcake, and confetti over the meadow. | Party Pip, cupcake, and confetti over the beach. | Party Pip, cupcake, and confetti over the camp scene. |
| **Easter** — calculated annually | Eggs sit on the desk; the basket rests on the floor. | Decorated eggs and a basket rest together on the meadow ground. | Decorated eggs and a basket rest together on the sand. | Decorated eggs and a basket rest together near the camp ground. |
| **Sham el-Nessim** — day after Orthodox Easter | Eggs sit on the desk; the basket and green onion rest on the floor. | Eggs, basket, and green onion form a ground-level grouping. | Eggs, basket, and green onion form a ground-level grouping. | Eggs, basket, and green onion form a ground-level grouping. |
| **Mother’s Day** — Mar 21 | A bouquet sits at the lower-left of the office floor. | A bouquet rests on the meadow ground. | A bouquet rests on the beach ground. | A bouquet rests near the camp ground. |
| **Halloween** — Oct 31 | Witch Pip, a bat, pumpkin, and cauldron decorate the office. | Witch Pip, bat, pumpkin, and cauldron decorate the meadow. | Witch Pip, bat, pumpkin, and cauldron decorate the beach. | Witch Pip, bat, pumpkin, and cauldron decorate the camp scene. |
| **Egyptian national days** — Jan 25, Apr 25, Jun 30, Jul 23, Oct 6 | Two small flags are planted on the office floor. | Two small flags are planted on the meadow ground. | Two small flags are planted in the sand. | Two small flags are planted by the camp ground. |

### Date and overlap notes

- Ramadan and Eid dates are currently configured through **2028** in the watch-face code; later years need updated date ranges.
- Easter decorations follow the calculated Western Easter period and Orthodox Easter. Sham el-Nessim is the day after Orthodox Easter.
- Dec 31 and Jan 1 fall inside the Christmas date range. Outdoors, New Year fireworks take precedence over Christmas snowfall; Meadow still keeps its snowy ground. In the office, fireworks and snowfall are hidden, while the Christmas tree and Santa hat remain.
- Lower-scene decorations use ground-level anchors and avoid the treat bone, Pip, and HUD. The Ramadan fanous hangs beside the clock; the sheep is enlarged and placed clear of the bone. Beach keeps its palm in every season; Christmas uses that palm in place of the pine tree.

## Day, weather, and moon variations

- Outdoor scenes use the Cairo sunrise, day, sunset, and night skies. Clouds drift during the day; stars and fireflies appear at night.
- The moon has **16 calculated phase sprites** and is shown at night in outdoor scenes, except on the new-moon frame. The office hides the sun and moon.
- Beach waves animate in Beach; the campfire flickers in Night Camp. Weather outfits follow the weather sensor. Rain and holiday snow/fireworks overlays are suppressed in the office.
- The office uses its own bright room artwork rather than swapping to the outdoor sky and ground.

## Other on-face options

Open the gear to configure these settings:

| Setting | Options |
| --- | --- |
| **Left HUD slot** | Heart Rate, Steps, Calories, Stress, SpO₂ |
| **Right HUD slot** | Battery, Weather, second time zone (Montreal), Pip Happiness |
| **Mini album** | On / Off |
| **Scene** | Auto, Meadow, Beach, Night Camp |
| **Office** | Auto / Vacation |

The album can be tapped to open the larger photo viewer. Its already-framed Polaroid stays visible over every scene when enabled, without an extra board or mount. The clock follows the watch’s 12/24-hour setting.

For interaction details and current implementation notes, see [README.md](README.md), [watchface/index.js](watchface/index.js), and [watchface/scene_rules.mjs](watchface/scene_rules.mjs).
