import {
  createWidget,
  widget,
  prop,
  event,
  show_level,
} from '@zos/ui'
import {
  Time, HeartRate, Battery, Step, Weather, Calorie, Stress, BloodOxygen,
} from '@zos/sensor'
import { LocalStorage } from '@zos/storage'
import { getTimeFormat, TIME_FORMAT_12 } from '@zos/settings'
import { PHOTO_COUNT } from './photo_manifest'
import { BUBBLES } from './speech_manifest'
import { SETTINGS_LABELS, SETTINGS_VALUES, STAT_LABELS } from './settings_manifest'
import { getFetchAnimationPose } from './fetch_animation.mjs'
import { calendarHolidayFlags, isBeachCity, isOfficeHours, moonPhaseIndex } from './scene_rules.mjs'

// ---------------------------------------------------------------------------
// Configuration & Holiday Constants (easily customizable!)
// ---------------------------------------------------------------------------
const SCREEN_W = 466
const SCREEN_H = 466
const SCENES = ['meadow', 'beach', 'camp']
const SCENE_MODES = ['auto', 'meadow', 'beach', 'camp']
const RAMADAN_LANTERN = { x: 70, y: 76, w: 32, h: 61 }

const SCENE_DECOR = {
  meadow: {
    tree: { x: 42, y: 212, w: 84, h: 114 },
    banner: { x: 113, y: 16 },
    sheep: { x: 62, y: 310, min: 60, max: 64, w: 72, h: 56 },
    accent: { x: 40, y: 222, groundY: 300 },
    ramadanTable: { x: 40, y: 326 },
    valentineGift: { x: 32, y: 252, w: 60, h: 48 },
    bouquet: { x: 42, y: 302, w: 42, h: 60 },
    easterEggs: { x: 42, y: 330, w: 50, h: 34 },
    christmasGifts: { x: 45, y: 326, w: 48, h: 36 },
    birthdayCupcake: { x: 42, y: 304, w: 42, h: 36 },
    easterBasket: { x: 92, y: 336, w: 34, h: 29 },
    shamOnion: { x: 118, y: 332, w: 18, h: 31 },
    nationalFlags: [{ x: 40, y: 330 }, { x: 90, y: 330 }],
    halloweenGround: { pumpkin: { x: 40, y: 300 }, cauldron: { x: 92, y: 326 } },
    fireworks: [{ x: 28, y: 170 }, { x: 378, y: 112 }],
  },
  beach: {
    tree: { x: 24, y: 206, w: 84, h: 114 },
    banner: { x: 113, y: 16 },
    sheep: { x: 62, y: 310, min: 60, max: 64, w: 72, h: 56 },
    accent: { x: 44, y: 220, groundY: 306 },
    ramadanTable: { x: 40, y: 326 },
    valentineGift: { x: 40, y: 258, w: 60, h: 48 },
    bouquet: { x: 42, y: 302, w: 42, h: 60 },
    easterEggs: { x: 42, y: 330, w: 50, h: 34 },
    christmasGifts: { x: 45, y: 326, w: 48, h: 36 },
    birthdayCupcake: { x: 40, y: 306, w: 42, h: 36 },
    easterBasket: { x: 92, y: 336, w: 34, h: 29 },
    shamOnion: { x: 118, y: 332, w: 18, h: 31 },
    nationalFlags: [{ x: 40, y: 330 }, { x: 90, y: 330 }],
    halloweenGround: { pumpkin: { x: 40, y: 306 }, cauldron: { x: 92, y: 326 } },
    fireworks: [{ x: 28, y: 170 }, { x: 378, y: 112 }],
  },
  camp: {
    tree: { x: 30, y: 208, w: 84, h: 114 },
    banner: { x: 113, y: 16 },
    sheep: { x: 62, y: 310, min: 60, max: 64, w: 72, h: 56 },
    accent: { x: 40, y: 218, groundY: 300 },
    ramadanTable: { x: 40, y: 326 },
    valentineGift: { x: 32, y: 252, w: 60, h: 48 },
    bouquet: { x: 42, y: 302, w: 42, h: 60 },
    easterEggs: { x: 42, y: 330, w: 50, h: 34 },
    christmasGifts: { x: 45, y: 326, w: 48, h: 36 },
    birthdayCupcake: { x: 42, y: 304, w: 42, h: 36 },
    easterBasket: { x: 92, y: 336, w: 34, h: 29 },
    shamOnion: { x: 118, y: 332, w: 18, h: 31 },
    nationalFlags: [{ x: 40, y: 330 }, { x: 90, y: 330 }],
    halloweenGround: { pumpkin: { x: 40, y: 300 }, cauldron: { x: 92, y: 326 } },
    fireworks: [{ x: 28, y: 170 }, { x: 378, y: 112 }],
  },
  office: {
    tree: { x: 45, y: 68, w: 84, h: 114 },
    banner: { x: 113, y: 16 },
    sheep: { x: 62, y: 310, min: 60, max: 64, w: 72, h: 56 },
    accent: { x: 48, y: 176, groundY: 314 },
    ramadanTable: { x: 40, y: 326 },
    valentineGift: { x: 46, y: 326, w: 42, h: 36, src: 'sprites/holiday_valentine_gift_office.png' },
    bouquet: { x: 42, y: 302, w: 42, h: 60 },
    easterEggs: { x: 36, y: 282, w: 48, h: 32, src: 'sprites/holiday_eggs_office.png' },
    easterBasket: { x: 42, y: 326, w: 42, h: 36 },
    shamOnion: { x: 94, y: 326, w: 30, h: 42 },
    nationalFlags: [{ x: 40, y: 330 }, { x: 90, y: 330 }],
    christmasGifts: { x: 132, y: 146, w: 48, h: 36 },
    birthdayCupcake: { x: 42, y: 326, w: 42, h: 36 },
    halloweenGround: { pumpkin: { x: 42, y: 326 }, cauldron: { x: 92, y: 326 } },
    fireworks: [{ x: 28, y: 170 }, { x: 378, y: 112 }],
  },
}

// Tilted Polaroid album geometry (matches scripts/polaroid_helper.py output)
const ALBUM_X = 284
const ALBUM_Y = 172
const ALBUM_W = 152
const ALBUM_H = 180

// Tap-to-enlarge photo viewer geometry (crisp 300x300 master in a rounded retro card)
const ZOOM_FRAME_X = 67
const ZOOM_FRAME_Y = 49
const ZOOM_FRAME_W = 332
const ZOOM_FRAME_H = 368
const ZOOM_PHOTO_X = 83
const ZOOM_PHOTO_Y = 65
const ZOOM_PHOTO_W = 300
const ZOOM_PHOTO_H = 300
const ZOOM_BACKDROP_ALPHA = 204 // ~80% black
const ZOOM_CLOSE_X = 352
const ZOOM_CLOSE_Y = 42
const ZOOM_CLOSE_SIZE = 28
const ZOOM_NAV_W = 44
const ZOOM_NAV_H = 76
const ZOOM_NAV_Y = 196

// In-face settings overlay geometry (panel 340x300 centered, fully inside round bezel)
const GEAR_X = 100
const GEAR_Y = 46
const GEAR_W = 24
const GEAR_H = 24

const SETTINGS_PANEL_X = 63
const SETTINGS_PANEL_Y = 83
const SETTINGS_PANEL_W = 340
const SETTINGS_PANEL_H = 300
const SETTINGS_BACKDROP_ALPHA = 217 // ~85% black
const SETTINGS_ROW_Y = [120, 160, 200, 240, 280]
const SETTINGS_ROW_H = 39
const SETTINGS_CLOSE_X = 143
const SETTINGS_CLOSE_Y = 344
const SETTINGS_CLOSE_W = 180
const SETTINGS_CLOSE_H = 30

// Configurable bottom stat slots
const LEFT_STAT_OPTIONS = ['hr', 'steps', 'calories', 'stress', 'spo2']
const RIGHT_STAT_OPTIONS = ['battery', 'weather', 'tz_mtl', 'happiness']
const STAT_ICON_W = 24
const STAT_ICON_H = 21
const STAT_ICON_Y = 365
const STAT_LEFT_ICON_X = 104
const STAT_RIGHT_ICON_X = 254
const STAT_LEFT_DIGITS_X = 134
const STAT_RIGHT_DIGITS_X = 282
const STAT_DIGITS_Y = 368
const STAT_DIGIT_SIZE = 15
const STAT_DIGIT_STEP = 15
const STAT_DIGIT_SLOTS = 5
const STAT_LABEL_GAP = 4
const STAT_LABEL_Y = 370

const STAT_META = {
  hr: { icon: 'heart', label: 'bpm', setting: 'heart_rate' },
  steps: { icon: 'steps', label: 'steps', setting: 'steps' },
  calories: { icon: 'calories', label: 'kcal', setting: 'calories' },
  stress: { icon: 'stress', label: 'stress', setting: 'stress' },
  spo2: { icon: 'spo2', label: 'spo2', setting: 'spo2' },
  battery: { icon: 'battery', label: 'pct', setting: 'battery' },
  weather: { icon: 'weather', label: 'temp', setting: 'weather' },
  tz_mtl: { icon: 'clock', label: 'mtl', setting: 'tz_mtl' },
  happiness: { icon: 'happy', label: 'happy', setting: 'happiness' },
}

const SETTING_ROWS = [
  { key: 'left', labelKey: 'lbl_left', end: 'start' },
  { key: 'right', labelKey: 'lbl_right', end: 'end' },
  { key: 'album', labelKey: 'lbl_album', end: 'end' },
  { key: 'scene', labelKey: 'lbl_scene', end: 'end' },
  { key: 'office', labelKey: 'lbl_office', end: 'end' },
]

// Sensor constructor/method registry (defensive across Zepp OS 3.x/4.x minor API differences)
const SENSOR_DEFS = {
  hr: { Ctor: HeartRate, on: ['onCurrentChange', 'onChange'], off: ['offCurrentChange', 'offChange'] },
  battery: { Ctor: Battery, on: ['onChange'], off: ['offChange'] },
  step: { Ctor: Step, on: ['onChange'], off: ['offChange'] },
  weather: { Ctor: Weather, on: ['onChange'], off: ['offChange'] },
  calorie: { Ctor: Calorie, on: ['onChange'], off: ['offChange'] },
  stress: { Ctor: Stress, on: ['onCurrentChange', 'onChange'], off: ['offCurrentChange', 'offChange'] },
  spo2: { Ctor: BloodOxygen, on: ['onCurrentChange', 'onChange'], off: ['offCurrentChange', 'offChange'] },
}
const CORE_SENSORS = ['hr', 'battery', 'step', 'weather']

// Animation tick rates (battery-friendly single timer: 250-400ms idle)
const IDLE_TICK_MS = 300
const REACTION_TICK_MS = 200
const FEED_TICK_MS = 120 // smooth 10-frame toss/chew/gulp cycle
const FETCH_RENDER_MS = 100
const EAT_FRAMES = 10

// Pip home position & gesture timing
const PIP_HOME_X = 138
const PIP_HOME_Y = 174
const PIP_W = 156
const PIP_H = 192
const LONG_PRESS_MS = 600
const TAP_CHAIN_MS = 320

// Sensor-driven mood thresholds
const LOW_BATTERY_PCT = 20
const CHARGE_HOLD_MS = 45000
const HR_EXCITED_ON = 110
const HR_EXCITED_OFF = 105
const STRETCH_START_HOUR = 7
const STRETCH_END_HOUR = 8
const STRETCH_END_MINUTE = 30
const STEP_MILESTONE_RATIOS = [0.5, 0.75, 1.0, 1.25, 1.5]
const STEP_ABSOLUTE_MILESTONES = [2500, 5000, 7500, 10000, 15000]
const MICRO_MIN_MS = 45000
const MICRO_MAX_MS = 60000

// Weather condition codes (Weather.getForecast().forecastData.data[0].index)
const WEATHER_RAIN = [1, 5, 7, 10, 12, 15, 18, 19, 20, 21, 24, 27]
const WEATHER_SNOW = [2, 6, 8, 9, 12, 16, 19, 20]
const WEATHER_SUNNY = [3, 28]

// Mood-based contextual speech phrase pools
const PHRASES_NORMAL = ['woof', 'walk', 'petme', 'treat']
const PHRASES_HIGH_HR = ['zoomies', 'run']
const PHRASES_SLEEP = ['zzz']
const PHRASES_LOW_BAT = ['tired']

// Cairo, Egypt solar coordinates
const CAIRO_LAT = 30.0444
const CAIRO_LNG = 31.2357

// Sleeping hours (23:00 – 06:59)
const SLEEP_START_HOUR = 23
const SLEEP_END_HOUR = 7

// Configurable Islamic holiday ranges (lunar dates shift ~10–11 days/year)
const RAMADAN_RANGES = [
  { year: 2026, sm: 2, sd: 18, em: 3, ed: 19 },
  { year: 2027, sm: 2, sd: 8, em: 3, ed: 9 },
  { year: 2028, sm: 1, sd: 28, em: 2, ed: 26 },
]
const EID_FITR_RANGES = [
  { year: 2026, sm: 3, sd: 20, em: 3, ed: 22 },
  { year: 2027, sm: 3, sd: 10, em: 3, ed: 12 },
  { year: 2028, sm: 2, sd: 27, em: 2, ed: 29 },
]
const EID_ADHA_RANGES = [
  { year: 2026, sm: 5, sd: 27, em: 5, ed: 30 },
  { year: 2027, sm: 5, sd: 16, em: 5, ed: 19 },
  { year: 2028, sm: 5, sd: 5, em: 5, ed: 8 },
]

// Birthday / Special Dates (default: 20 Nov)
const BIRTHDAY_DATES = [
  { m: 11, d: 20 },
]

// LocalStorage keys
const STORE_PHOTO_IDX = 'pip_photo_index'
const STORE_SCENE_IDX = 'pip_scene_index'
const STORE_SCENE_MODE = 'pip_scene_mode'
const STORE_LAST_FED = 'pip_last_fed_ts'
const STORE_STEP_DAY = 'pip_step_day'
const STORE_STEP_MILESTONE = 'pip_step_milestone'
const STORE_STRETCH_DAY = 'pip_stretch_day'
const STORE_LEFT_STAT = 'pip_left_stat'
const STORE_RIGHT_STAT = 'pip_right_stat'
const STORE_ALBUM_ON = 'pip_album_on'
const STORE_OFFICE_ON = 'pip_office_on'

// Zepp OS Time.getDay(): 1 = Mon ... 7 = Sun; getMonth(): 1..12
const DAY_NAMES = ['MON', 'TUE', 'WED', 'THU', 'FRI', 'SAT', 'SUN']
const MONTH_NAMES = ['JAN', 'FEB', 'MAR', 'APR', 'MAY', 'JUN', 'JUL', 'AUG', 'SEP', 'OCT', 'NOV', 'DEC']

// ---------------------------------------------------------------------------
// Solar & Holiday Helpers (Cairo, Egypt)
// ---------------------------------------------------------------------------
function getDayOfYear(year, month, day) {
  const days = [31, (year % 4 === 0 && (year % 100 !== 0 || year % 400 === 0)) ? 29 : 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
  let n = day
  for (let i = 0; i < month - 1; i++) n += days[i]
  return n
}

function getCairoSunriseSunset(year, month, day) {
  try {
    const doy = getDayOfYear(year, month, day)
    const rad = Math.PI / 180
    const tz = (month >= 5 && month <= 10) ? 3 : 2
    const gamma = (2 * Math.PI / 365) * (doy - 1)
    const eqtime = 229.18 * (
      0.000075 + 0.001868 * Math.cos(gamma) - 0.032077 * Math.sin(gamma) -
      0.014615 * Math.cos(2 * gamma) - 0.040849 * Math.sin(2 * gamma)
    )
    const decl = (
      0.006918 - 0.399912 * Math.cos(gamma) + 0.070257 * Math.sin(gamma) -
      0.006758 * Math.cos(2 * gamma) + 0.000907 * Math.sin(2 * gamma) -
      0.002697 * Math.cos(3 * gamma) + 0.00148 * Math.sin(3 * gamma)
    )
    const haCos = Math.cos(90.833 * rad) / (Math.cos(CAIRO_LAT * rad) * Math.cos(decl)) -
      Math.tan(CAIRO_LAT * rad) * Math.tan(decl)
    if (haCos < -1 || haCos > 1) return { sunrise: 6.0, sunset: 18.0 }
    const haDeg = Math.acos(haCos) / rad
    return {
      sunrise: (720 - 4 * (CAIRO_LNG + haDeg) - eqtime + tz * 60) / 60,
      sunset: (720 - 4 * (CAIRO_LNG - haDeg) - eqtime + tz * 60) / 60,
    }
  } catch (e) {
    return { sunrise: 6.0, sunset: 18.0 }
  }
}

function getSkyPhase(year, month, day, hour, minute) {
  const mins = hour * 60 + minute
  const { sunrise, sunset } = getCairoSunriseSunset(year, month, day)
  const srStart = Math.max(5 * 60, Math.round(sunrise * 60 - 40))
  const srEnd = Math.min(8 * 60 + 15, Math.max(7 * 60 + 30, Math.round(sunrise * 60 + 95)))
  const ssStart = Math.max(16 * 60 + 45, Math.round(sunset * 60 - 50))
  const ssEnd = Math.min(20 * 60, Math.max(19 * 60, Math.round(sunset * 60 + 60)))

  if (mins >= srStart && mins < srEnd) return 'sunrise'
  if (mins >= srEnd && mins < ssStart) return 'day'
  if (mins >= ssStart && mins < ssEnd) return 'sunset'
  return 'night'
}

function inDateRanges(ranges, year, month, day) {
  const val = month * 100 + day
  for (let i = 0; i < ranges.length; i++) {
    const r = ranges[i]
    if (r.year && r.year !== year) continue
    if (val >= r.sm * 100 + r.sd && val <= r.em * 100 + r.ed) return true
  }
  return false
}

function getHolidayFlags(year, month, day) {
  const calendar = calendarHolidayFlags(year, month, day)
  const isChristmas = (month === 12 && day >= 15) || (month === 1 && day <= 7)
  const isRamadan = !calendar.isValentines && inDateRanges(RAMADAN_RANGES, year, month, day)
  const isEidFitr = inDateRanges(EID_FITR_RANGES, year, month, day)
  const isEidAdha = inDateRanges(EID_ADHA_RANGES, year, month, day)
  let isBirthday = false
  for (let i = 0; i < BIRTHDAY_DATES.length; i++) {
    if (BIRTHDAY_DATES[i].m === month && BIRTHDAY_DATES[i].d === day) {
      isBirthday = true
      break
    }
  }
  return {
    isChristmas,
    isRamadan,
    isEidFitr,
    isEidAdha,
    isEid: isEidFitr || isEidAdha,
    isBirthday,
    ...calendar,
  }
}

function holidayPropsFor(holidays, sceneName, t) {
  const layout = SCENE_DECOR[sceneName]
  const anchor = layout.accent
  const props = []
  if (holidays.isChristmas) {
    props.push({
      src: 'sprites/holiday_gifts.png',
      ...layout.christmasGifts,
    })
  }
  if (holidays.isRamadan) {
    props.push({
      src: 'sprites/holiday_ramadan_table.png',
      ...layout.ramadanTable,
      w: 48,
      h: 32,
    })
  }
  if (holidays.isNewYear && sceneName !== 'office') {
    props.push({ src: 'sprites/holiday_firework_0.png', ...layout.fireworks[0], w: 48, h: 48 })
    props.push({ src: 'sprites/holiday_firework_1.png', ...layout.fireworks[1], w: 48, h: 48 })
  }
  if (holidays.isValentines) {
    const bob = Math.round(Math.sin(t * 1.4) * 5)
    props.push({ src: 'sprites/holiday_heart.png', x: anchor.x, y: anchor.y + bob, w: 24, h: 24 })
    props.push({ src: 'sprites/holiday_heart.png', x: anchor.x + 56, y: anchor.y + 12 - bob, w: 24, h: 24 })
    props.push({
      src: 'sprites/holiday_valentine_gift.png',
      ...layout.valentineGift,
    })
  }
  if (holidays.isHalloween) {
    props.push({ src: 'sprites/holiday_bat.png', x: anchor.x + 12, y: anchor.y, w: 42, h: 30 })
    props.push({ src: 'sprites/holiday_pumpkin.png', ...layout.halloweenGround.pumpkin, w: 42, h: 36 })
    props.push({ src: 'sprites/holiday_cauldron.png', ...layout.halloweenGround.cauldron, w: 42, h: 36 })
  }
  if (holidays.isBirthday) {
    props.push({ src: 'sprites/holiday_cupcake.png', ...layout.birthdayCupcake })
  }
  if (holidays.isEaster || holidays.isShamElNessim) {
    props.push({
      src: 'sprites/holiday_eggs.png',
      ...layout.easterEggs,
    })
    props.push({ src: 'sprites/holiday_easter_basket.png', ...layout.easterBasket })
    if (holidays.isShamElNessim) {
      props.push({
        src: 'sprites/holiday_onion.png',
        ...(layout.shamOnion || { x: anchor.x + 68, y: anchor.groundY - 42 }),
      })
    }
  }
  if (holidays.isMothersDay) {
    props.push({
      src: 'sprites/holiday_bouquet.png',
      ...layout.bouquet,
    })
  }
  if (holidays.isEgyptNationalDay) {
    layout.nationalFlags.forEach((position) => {
      props.push({ src: 'sprites/holiday_flag.png', ...position, w: 48, h: 30 })
    })
  }
  return props.slice(0, 4)
}

function holidayIdleSprite(holidays, tick) {
  if (holidays.isChristmas) return `sprites/pip_holiday_santa_${Math.floor(tick / 4) % 2}.png`
  if (holidays.isHalloween) return `sprites/pip_holiday_witch_${Math.floor(tick / 4) % 2}.png`
  if (holidays.isBirthday) return `sprites/pip_holiday_birthday_${Math.floor(tick / 4) % 2}.png`
  if (holidays.isValentines) return 'sprites/pip_holiday_valentine.png'
  if (holidays.isRamadan) return 'sprites/pip_holiday_ramadan.png'
  if (holidays.isShamElNessim) return 'sprites/pip_holiday_sham.png'
  if (holidays.isEaster) return 'sprites/pip_holiday_easter.png'
  if (holidays.isEid || holidays.isEidAdha) return 'sprites/pip_holiday_eid.png'
  return null
}

function isSleepHour(hour) {
  return hour >= SLEEP_START_HOUR || hour < SLEEP_END_HOUR
}

function use12HourFormat(timeSensor) {
  try {
    return getTimeFormat() === TIME_FORMAT_12
  } catch (e) {
    try {
      return timeSensor.getFormatHour() === 12
    } catch (e2) {
      return true
    }
  }
}

function charToGlyphKey(ch) {
  if (ch === '•') return 'dot'
  if (ch === '%') return 'pct'
  if (ch === '-') return 'dash'
  if (ch === ':') return 'colon'
  return ch
}

function extractReading(v) {
  if (typeof v === 'number' && !isNaN(v)) return v
  // Stress / BloodOxygen return { value, time, ... } objects
  if (v && typeof v === 'object' && typeof v.value === 'number' && !isNaN(v.value)) {
    return v.value
  }
  return null
}

function isValidReading(v) {
  return typeof v === 'number' && !isNaN(v) && v > 0
}

function firstValidReading(a, b) {
  const va = extractReading(a)
  if (isValidReading(va)) return va
  const vb = extractReading(b)
  if (isValidReading(vb)) return vb
  return null
}

// Day-of-month of the Nth Sunday in a month (month is 0-based).
function nthSundayDay(year, month, n) {
  const firstDow = new Date(Date.UTC(year, month, 1)).getUTCDay()
  return 1 + ((7 - firstDow) % 7) + (n - 1) * 7
}

// Montreal (America/Toronto) current hour/minute: EST (UTC-5) / EDT (UTC-4, Mar-Nov).
function getMontrealTime(nowMs) {
  try {
    const year = new Date(nowMs).getUTCFullYear()
    const dstStart = Date.UTC(year, 2, nthSundayDay(year, 2, 2), 7, 0, 0) // 02:00 EST = 07:00 UTC
    const dstEnd = Date.UTC(year, 10, nthSundayDay(year, 10, 1), 6, 0, 0) // 02:00 EDT = 06:00 UTC
    const isDst = nowMs >= dstStart && nowMs < dstEnd
    let localOffsetMin = 120 // safe fallback: UTC+2 (Cairo)
    try {
      const off = -new Date(nowMs).getTimezoneOffset()
      if (typeof off === 'number' && !isNaN(off)) localOffsetMin = off
    } catch (e) {}
    const mtlOffsetMin = isDst ? -240 : -300
    const mtl = new Date(nowMs + (mtlOffsetMin - localOffsetMin) * 60000)
    return { hour: mtl.getUTCHours(), minute: mtl.getUTCMinutes() }
  } catch (e) {
    return null
  }
}

// ---------------------------------------------------------------------------
// WatchFace Definition
// ---------------------------------------------------------------------------
WatchFace({
  onInit() {
    this.storage = new LocalStorage()
    const totalPhotos = Math.max(1, PHOTO_COUNT)

    // Persistent state
    this.photoIndex = this._readInt(STORE_PHOTO_IDX, 0, 0, totalPhotos - 1)
    this.sceneIndex = this._readInt(STORE_SCENE_IDX, 0, 0, SCENES.length - 1)
    const savedSceneIndex = this.storage.getItem(STORE_SCENE_IDX, null)
    this.sceneMode = this._readChoice(
      STORE_SCENE_MODE,
      SCENE_MODES,
      savedSceneIndex === null ? 'auto' : SCENES[this.sceneIndex]
    )
    this.lastFedTs = this._readNum(STORE_LAST_FED, 0)
    this.stepDay = this.storage.getItem(STORE_STEP_DAY, '') || ''
    this.stepMilestone = this._readInt(STORE_STEP_MILESTONE, -1, -1, 20)
    this.stretchDay = this.storage.getItem(STORE_STRETCH_DAY, '') || ''
    this.leftStat = this._readChoice(STORE_LEFT_STAT, LEFT_STAT_OPTIONS, 'hr')
    this.rightStat = this._readChoice(STORE_RIGHT_STAT, RIGHT_STAT_OPTIONS, 'battery')
    this.albumOn = this.storage.getItem(STORE_ALBUM_ON, '1') !== '0'
    this.officeEnabled = this.storage.getItem(STORE_OFFICE_ON, '1') !== '0'

    // Overlay state: null (normal watch face) | 'photo' (enlarged photo) | 'settings'
    this.overlayMode = null

    // Dynamic animation state (single lightweight loop!)
    this.tick = 0
    this.tickMs = IDLE_TICK_MS
    this.animTimer = null
    this.fetchRenderTimer = null
    this.pipDownTimer = null
    this.reactionMode = null // poke | feed | fetch | belly | trick | playdead | celebrate | stretch | micro
    this.reactionUntil = 0
    this.reactionStartTick = 0
    this.pokeCount = 0
    this.pipX = PIP_HOME_X
    this.pipY = PIP_HOME_Y
    this.fetchDir = -1
    this.fetchCount = 0
    this.fetchStartTs = 0

    // Gesture tracking (long-press, double/triple tap)
    this.pipDownTs = 0
    this.longPressFired = false
    this.lastPipTapTs = 0
    this.pipTapChain = 0

    // Mood speech bubble
    this.speechSlug = null
    this.speechUntil = 0

    // Idle micro-actions & butterfly chase
    this.microMode = null
    this.microUntil = 0
    this.microStartTs = 0
    this.nextMicroTs = Date.now() + 8000 + Math.floor(Math.random() * 9000)
    this.nextButterflyTs = Date.now() + MICRO_MIN_MS + Math.floor(Math.random() * (MICRO_MAX_MS - MICRO_MIN_MS))
    this.nextOfficePlaneTs = 0
    this.officePlaneStart = 0
    this.officeWasActive = false
    this.butterflyX = -24
    this.butterflyY = 200

    // Step goal / sensor state
    this.stepValue = 0
    this.stepTarget = 0
    this.lastCelebrateTs = 0
    this.isCharging = false
    this.chargeUntil = 0
    this.weatherKind = null
    this.weatherTemp = null
    this.weatherCity = ''

    // Drifting cloud positions (x wraps smoothly across canvas!)
    this.cloudPos = {
      lg: 318,
      md: 170,
      sm: 44,
    }
    // Wandering sheep position (Eid al-Adha)
    this.sheepX = 62
    this.sheepDir = 1

    // Sensors
    this.hrValue = 0
    this.hrExcited = false
    this.batteryValue = 84
    this.batteryInit = false
    this.isPaused = false
    this.needsPhotoAdvance = false
    this.lastAdvanceTs = 0
    this.cachedInfo = null

    // Active sensor registry (only active stat sensors get instantiated/subscribed)
    this.sensors = {}
    this.sensorHandlers = {}
    this.hrSensor = null
    this.batterySensor = null
    this.stepSensor = null
    this.weatherSensor = null
    this.statValues = {
      hr: null,
      steps: null,
      calories: null,
      stress: null,
      spo2: null,
      battery: null,
      weather: null,
    }
    // Used by the enhanced read-only fields (weather temperature + happiness)
    this.timeSensor = new Time()

    this.w = {
      dateChars: [],
      clockSlots: [],
      aodDateChars: [],
      aodClockSlots: [],
      bpmDigits: [],
      batDigits: [],
      leftDigits: [],
      rightDigits: [],
      floatHearts: [],
      settingsLabels: [],
      settingsValues: [],
      settingsChevrons: [],
      settingsHits: [],
      holidayProps: [],
    }
  },

  build() {
    this._createNormalWidgets()
    this._createAodWidgets()
    this._bindEvents()
    this._syncSensorSubscriptions()
    this._syncAll()
    this._checkStepState()
    this._checkMorningStretch()
    this._startLoop(this.reactionMode === 'feed' ? FEED_TICK_MS
      : (this.reactionMode ? REACTION_TICK_MS : IDLE_TICK_MS))
    this._startFetchRenderLoop()
  },

  onResume() {
    this._handleWakeResume()
  },

  onPause() {
    this._handlePause()
  },

  onDestroy() {
    this._stopTimers()
    this._releaseAllSensors()
  },

  // -------------------------------------------------------------------------
  // Persistence Helpers
  // -------------------------------------------------------------------------
  _readChoice(key, options, fallback) {
    try {
      const v = this.storage.getItem(key, fallback)
      if (options.indexOf(v) >= 0) return v
    } catch (e) {}
    return fallback
  },

  _readInt(key, fallback, minVal, maxVal) {
    try {
      const n = parseInt(this.storage.getItem(key, fallback), 10)
      if (isNaN(n)) return fallback
      return Math.max(minVal, Math.min(maxVal, n))
    } catch (e) {
      return fallback
    }
  },

  _readNum(key, fallback) {
    try {
      const n = Number(this.storage.getItem(key, fallback))
      return isNaN(n) ? fallback : n
    } catch (e) {
      return fallback
    }
  },

  _save(key, value) {
    try {
      this.storage.setItem(key, value)
    } catch (e) {}
  },

  // -------------------------------------------------------------------------
  // Lifecycle & Wake-Event Polaroid Photo Cycling (Photo ONLY — bg stays!)
  // -------------------------------------------------------------------------
  _handleWakeResume() {
    this.isPaused = false
    // Safety: never restore an overlay after AOD / wake
    this._closeOverlays()
    const now = Date.now()
    const totalPhotos = Math.max(1, PHOTO_COUNT)

    // Advance ONLY the tilted Polaroid photo strictly once per wake!
    if (this.needsPhotoAdvance && (now - this.lastAdvanceTs > 500)) {
      this.needsPhotoAdvance = false
      this.lastAdvanceTs = now
      this.photoIndex = (this.photoIndex + 1) % totalPhotos
      this._save(STORE_PHOTO_IDX, this.photoIndex)
    }

    this._refreshWeather()
    this._checkStepState()
    this._syncAll()
    this._checkMorningStretch()
    const tickMs = this.reactionMode === 'feed' ? FEED_TICK_MS
      : (this.reactionMode ? REACTION_TICK_MS : IDLE_TICK_MS)
    this._startLoop(tickMs)
    this._startFetchRenderLoop()
  },

  _handlePause() {
    this.isPaused = true
    this.needsPhotoAdvance = true
    // Auto-close enlarged photo viewer / settings overlay when screen turns off
    this._closeOverlays()
    this._stopTimers()
  },

  // -------------------------------------------------------------------------
  // Layered Animated Widget Creation (Normal + Static Pure-Black AOD)
  // -------------------------------------------------------------------------
  _createNormalWidgets() {
    const N = show_level.ONLY_NORMAL

    // Layer 1: Sky gradient (switches by Cairo solar phase)
    this.w.sky = createWidget(widget.IMG, {
      x: 0,
      y: 0,
      w: SCREEN_W,
      h: SCREEN_H,
      src: 'bg/sky_day.png',
      show_level: N,
    })

    // Layer 2: Twinkling night stars (3-frame animated swap)
    this.w.stars = createWidget(widget.IMG, {
      x: 0,
      y: 0,
      w: 466,
      h: 220,
      src: 'sprites/stars_0.png',
      show_level: N,
    })
    this.w.stars.setProperty(prop.VISIBLE, false)

    // Layer 3: Arcing Sun / Crescent Moon
    this.w.celestial = createWidget(widget.IMG, {
      x: 62,
      y: 106,
      w: 60,
      h: 60,
      src: 'sprites/sun.png',
      show_level: N,
    })

    // Layer 4: 3 Separate Drifting Clouds (different speeds & wrap-around!)
    this.w.cloudLg = createWidget(widget.IMG, {
      x: this.cloudPos.lg,
      y: 94,
      w: 84,
      h: 32,
      src: 'sprites/cloud_lg.png',
      show_level: N,
    })
    this.w.cloudMd = createWidget(widget.IMG, {
      x: this.cloudPos.md,
      y: 158,
      w: 72,
      h: 28,
      src: 'sprites/cloud_md.png',
      show_level: N,
    })
    this.w.cloudSm = createWidget(widget.IMG, {
      x: this.cloudPos.sm,
      y: 196,
      w: 56,
      h: 24,
      src: 'sprites/cloud_sm.png',
      show_level: N,
    })

    // Layer 5: Transparent Ground / Horizon Layer (sits IN FRONT of lower sky)
    this.w.ground = createWidget(widget.IMG, {
      x: 0,
      y: 266,
      w: SCREEN_W,
      h: 200,
      src: 'bg/ground_meadow_day.png',
      show_level: N,
    })

    // Layer 6: Animated Beach Waves (3-frame shore loop)
    this.w.waves = createWidget(widget.IMG, {
      x: 0,
      y: 274,
      w: 466,
      h: 48,
      src: 'sprites/wave_0.png',
      show_level: N,
    })
    this.w.waves.setProperty(prop.VISIBLE, false)

    // Layer 7: Animated Campfire Flame (2-frame flicker on Camp scene)
    this.w.campfire = createWidget(widget.IMG, {
      x: 92,
      y: 316,
      w: 40,
      h: 48,
      src: 'sprites/campfire_0.png',
      show_level: N,
    })
    this.w.campfire.setProperty(prop.VISIBLE, false)

    this.w.officePlane = createWidget(widget.IMG, {
      x: -48,
      y: 182,
      w: 48,
      h: 30,
      src: 'sprites/paper_plane_0.png',
      show_level: N,
    })
    this.w.officePlane.setProperty(prop.VISIBLE, false)

    // Layer 8: Night Fireflies (3-frame gentle drift above grass)
    this.w.fireflies = createWidget(widget.IMG, {
      x: 0,
      y: 256,
      w: 466,
      h: 200,
      src: 'sprites/fireflies_0.png',
      show_level: N,
    })
    this.w.fireflies.setProperty(prop.VISIBLE, false)

    // Layer 9: Animated Holiday Props (independent sprites!)
    this.w.xmasTree = createWidget(widget.IMG, {
      x: 42,
      y: 212,
      w: 84,
      h: 114,
      src: 'sprites/holiday_tree_0.png',
      show_level: N,
    })
    this.w.xmasTree.setProperty(prop.VISIBLE, false)

    this.w.beachPalm = createWidget(widget.IMG, {
      x: 24,
      y: 206,
      w: 84,
      h: 114,
      src: 'sprites/holiday_palm_tree.png',
      show_level: N,
    })
    this.w.beachPalm.setProperty(prop.VISIBLE, false)

    this.w.ramadanLantern = createWidget(widget.IMG, {
      x: RAMADAN_LANTERN.x,
      y: RAMADAN_LANTERN.y,
      w: RAMADAN_LANTERN.w,
      h: RAMADAN_LANTERN.h,
      src: 'sprites/holiday_ramadan_0.png',
      show_level: N,
    })
    this.w.ramadanLantern.setProperty(prop.VISIBLE, false)

    this.w.eidBanner = createWidget(widget.IMG, {
      x: 113,
      y: 16,
      w: 240,
      h: 48,
      src: 'sprites/holiday_eid_banner_0.png',
      show_level: N,
    })
    this.w.eidBanner.setProperty(prop.VISIBLE, false)

    this.w.eidSheep = createWidget(widget.IMG, {
      x: this.sheepX,
      y: 326,
      w: 72,
      h: 56,
      src: 'sprites/eid_sheep_0.png',
      show_level: N,
    })
    this.w.eidSheep.setProperty(prop.VISIBLE, false)

    for (let i = 0; i < 4; i++) {
      const propWidget = createWidget(widget.IMG, {
        x: 0,
        y: 0,
        w: 54,
        h: 60,
        src: 'sprites/holiday_bouquet.png',
        show_level: N,
      })
      propWidget.setProperty(prop.VISIBLE, false)
      this.w.holidayProps.push(propWidget)
    }

    // Layer 10: Date Header ("WED • DEC 09")
    for (let i = 0; i < 12; i++) {
      this.w.dateChars.push(
        createWidget(widget.IMG, {
          x: 138 + i * 18,
          y: 70,
          w: 15,
          h: 15,
          src: 'font/sm_day_W.png',
          show_level: N,
        })
      )
    }

    // Layer 11: Main Blocky Pixel Clock ("1:00 PM")
    for (let i = 0; i < 5; i++) {
      this.w.clockSlots.push(
        createWidget(widget.IMG, {
          x: 120 + i * 52,
          y: 108,
          w: 48,
          h: 56,
          src: 'font/clk_day_0.png',
          show_level: N,
        })
      )
    }
    this.w.ampm = createWidget(widget.IMG, {
      x: 378,
      y: 144,
      w: 48,
      h: 20,
      src: 'font/clk_day_pm.png',
      show_level: N,
    })
    this.w.ampm.setProperty(prop.VISIBLE, false)

    // Layer 12: Clickable Treat Bone + Discreet Scene Switcher button
    this.w.treatBone = createWidget(widget.IMG, {
      x: 84,
      y: 308,
      w: 42,
      h: 18,
      src: 'sprites/treat_bone.png',
      show_level: N,
    })
    this.w.sceneBtn = createWidget(widget.IMG, {
      x: 219,
      y: 398,
      w: 28,
      h: 28,
      src: 'ui/scene_meadow.png',
      show_level: N,
    })

    // Layer 12b: Fetch tennis ball & spontaneous butterfly
    this.w.ball = createWidget(widget.IMG, {
      x: 212,
      y: 245,
      w: 16,
      h: 14,
      src: 'sprites/tennis_ball.png',
      show_level: N,
    })
    this.w.ball.setProperty(prop.VISIBLE, false)

    this.w.butterfly = createWidget(widget.IMG, {
      x: -24,
      y: 200,
      w: 21,
      h: 18,
      src: 'sprites/butterfly_0.png',
      show_level: N,
    })
    this.w.butterfly.setProperty(prop.VISIBLE, false)

    // Layer 13: Pip (multi-frame animated virtual pet!)
    this.w.pip = createWidget(widget.IMG, {
      x: PIP_HOME_X,
      y: PIP_HOME_Y,
      w: PIP_W,
      h: PIP_H,
      src: 'sprites/pip_idle_0.png',
      show_level: N,
    })

    // Layer 14: Seasonal Pip hats
    this.w.hatSanta = createWidget(widget.IMG, {
      x: 175,
      y: 192,
      w: 72,
      h: 36,
      src: 'sprites/hat_santa.png',
      show_level: N,
    })
    this.w.hatSanta.setProperty(prop.VISIBLE, false)

    this.w.hatParty = createWidget(widget.IMG, {
      x: 185,
      y: 182,
      w: 45,
      h: 39,
      src: 'sprites/hat_party.png',
      show_level: N,
    })
    this.w.hatParty.setProperty(prop.VISIBLE, false)

    this.w.hatWitch = createWidget(widget.IMG, {
      x: 177,
      y: 184,
      w: 72,
      h: 42,
      src: 'sprites/hat_witch.png',
      show_level: N,
    })
    this.w.hatWitch.setProperty(prop.VISIBLE, false)

    // Layer 14b: Weather outfits & battery state overlays
    this.w.outfitSunglasses = createWidget(widget.IMG, {
      x: 177,
      y: 239,
      w: 51,
      h: 18,
      src: 'sprites/outfit_sunglasses.png',
      show_level: N,
    })
    this.w.outfitSunglasses.setProperty(prop.VISIBLE, false)

    this.w.outfitUmbrella = createWidget(widget.IMG, {
      x: 112,
      y: 196,
      w: 54,
      h: 60,
      src: 'sprites/outfit_umbrella.png',
      show_level: N,
    })
    this.w.outfitUmbrella.setProperty(prop.VISIBLE, false)

    this.w.outfitScarf = createWidget(widget.IMG, {
      x: 183,
      y: 266,
      w: 51,
      h: 18,
      src: 'sprites/outfit_scarf.png',
      show_level: N,
    })
    this.w.outfitScarf.setProperty(prop.VISIBLE, false)

    this.w.lowBatIcon = createWidget(widget.IMG, {
      x: 116,
      y: 250,
      w: 20,
      h: 14,
      src: 'sprites/low_battery_icon.png',
      show_level: N,
    })
    this.w.lowBatIcon.setProperty(prop.VISIBLE, false)

    this.w.chargeBolt = createWidget(widget.IMG, {
      x: 220,
      y: 184,
      w: 14,
      h: 20,
      src: 'sprites/charge_bolt.png',
      show_level: N,
    })
    this.w.chargeBolt.setProperty(prop.VISIBLE, false)

    // Floating hearts (belly rub)
    for (let i = 0; i < 3; i++) {
      this.w.floatHearts.push(
        createWidget(widget.IMG, {
          x: 198 + i * 18,
          y: 260 - i * 12,
          w: 24,
          h: 14,
          src: 'sprites/mini_heart.png',
          show_level: N,
        })
      )
      this.w.floatHearts[i].setProperty(prop.VISIBLE, false)
    }

    // Layer 15: Floating Reaction Bubbles, Sleeping Zzz, Dreaming Thought Bubble
    this.w.bubbleWoof = createWidget(widget.IMG, {
      x: 206,
      y: 174,
      w: 66,
      h: 30,
      src: 'sprites/bubble_woof.png',
      show_level: N,
    })
    this.w.bubbleWoof.setProperty(prop.VISIBLE, false)

    this.w.bubbleHeart = createWidget(widget.IMG, {
      x: 198,
      y: 170,
      w: 45,
      h: 33,
      src: 'sprites/bubble_heart.png',
      show_level: N,
    })
    this.w.bubbleHeart.setProperty(prop.VISIBLE, false)

    this.w.zzz = createWidget(widget.IMG, {
      x: 240,
      y: 242,
      w: 36,
      h: 44,
      src: 'sprites/zzz_0.png',
      show_level: N,
    })
    this.w.zzz.setProperty(prop.VISIBLE, false)

    this.w.dreamBubble = createWidget(widget.IMG, {
      x: 210,
      y: 218,
      w: 56,
      h: 48,
      src: 'sprites/dream_bone.png',
      show_level: N,
    })
    this.w.dreamBubble.setProperty(prop.VISIBLE, false)

    this.w.weatherFx = createWidget(widget.IMG, {
      x: 0,
      y: 0,
      w: 466,
      h: 360,
      src: 'sprites/snow_0.png',
      show_level: N,
    })
    this.w.weatherFx.setProperty(prop.VISIBLE, false)

    // Layer 16: Crisp small Polaroid photo (tilted thumbnail downsampled from
    // the 300x300 master; tap opens the tap-to-enlarge viewer)
    this.w.albumPhoto = createWidget(widget.IMG, {
      x: ALBUM_X,
      y: ALBUM_Y,
      w: ALBUM_W,
      h: ALBUM_H,
      src: `photos/thumb_${this.photoIndex}.png`,
      show_level: N,
    })

    // Layer 16b: Discreet gear (settings overlay)
    this.w.gearBtn = createWidget(widget.IMG, {
      x: GEAR_X,
      y: GEAR_Y,
      w: GEAR_W,
      h: GEAR_H,
      src: 'ui/gear_icon.png',
      show_level: N,
    })

    // Layer 18: Bottom Status Bar — configurable Left & Right stat slots
    // Legacy/default widgets for Heart Rate (left) and Battery (right)
    this.w.heartIcon = createWidget(widget.IMG, {
      x: 112,
      y: 367,
      w: 21,
      h: 18,
      src: 'font/hud_day_heart.png',
      show_level: N,
    })
    for (let i = 0; i < 3; i++) {
      this.w.bpmDigits.push(
        createWidget(widget.IMG, {
          x: 140 + i * 18,
          y: 368,
          w: 15,
          h: 15,
          src: 'font/sm_day_0.png',
          show_level: N,
        })
      )
    }
    this.w.bpmLabel = createWidget(widget.IMG, {
      x: 182,
      y: 368,
      w: 51,
      h: 15,
      src: 'font/hud_day_bpm.png',
      show_level: N,
    })

    this.w.batShell = createWidget(widget.IMG, {
      x: 256,
      y: 366,
      w: 33,
      h: 21,
      src: 'font/hud_day_battery.png',
      show_level: N,
    })
    this.w.batFill = createWidget(widget.FILL_RECT, {
      x: 261,
      y: 371,
      w: 18,
      h: 11,
      color: 0x233349,
      show_level: N,
    })
    for (let i = 0; i < 3; i++) {
      this.w.batDigits.push(
        createWidget(widget.IMG, {
          x: 296 + i * 18,
          y: 368,
          w: 15,
          h: 15,
          src: 'font/sm_day_0.png',
          show_level: N,
        })
      )
    }
    this.w.batPct = createWidget(widget.IMG, {
      x: 332,
      y: 368,
      w: 15,
      h: 15,
      src: 'font/sm_day_pct.png',
      show_level: N,
    })

    // Generic bottom-slot widgets for every selectable stat option
    this.w.leftIcon = createWidget(widget.IMG, {
      x: STAT_LEFT_ICON_X,
      y: STAT_ICON_Y,
      w: STAT_ICON_W,
      h: STAT_ICON_H,
      src: 'ui/stat_day_steps.png',
      show_level: N,
    })
    this.w.leftIcon.setProperty(prop.VISIBLE, false)
    this.w.leftLabel = createWidget(widget.IMG, {
      x: 200,
      y: 370,
      w: 34,
      h: 10,
      src: 'ui/stat_day_lbl_steps.png',
      show_level: N,
    })
    this.w.leftLabel.setProperty(prop.VISIBLE, false)
    this.w.rightIcon = createWidget(widget.IMG, {
      x: STAT_RIGHT_ICON_X,
      y: STAT_ICON_Y,
      w: STAT_ICON_W,
      h: STAT_ICON_H,
      src: 'ui/stat_day_happy.png',
      show_level: N,
    })
    this.w.rightIcon.setProperty(prop.VISIBLE, false)
    this.w.rightLabel = createWidget(widget.IMG, {
      x: 340,
      y: 370,
      w: 34,
      h: 10,
      src: 'ui/stat_day_lbl_happy.png',
      show_level: N,
    })
    this.w.rightLabel.setProperty(prop.VISIBLE, false)
    for (let i = 0; i < STAT_DIGIT_SLOTS; i++) {
      this.w.leftDigits.push(
        createWidget(widget.IMG, {
          x: STAT_LEFT_DIGITS_X + i * STAT_DIGIT_STEP,
          y: STAT_DIGITS_Y,
          w: STAT_DIGIT_SIZE,
          h: STAT_DIGIT_SIZE,
          src: 'font/sm_day_0.png',
          show_level: N,
        })
      )
      this.w.leftDigits[i].setProperty(prop.VISIBLE, false)
      this.w.rightDigits.push(
        createWidget(widget.IMG, {
          x: STAT_RIGHT_DIGITS_X + i * STAT_DIGIT_STEP,
          y: STAT_DIGITS_Y,
          w: STAT_DIGIT_SIZE,
          h: STAT_DIGIT_SIZE,
          src: 'font/sm_day_0.png',
          show_level: N,
        })
      )
      this.w.rightDigits[i].setProperty(prop.VISIBLE, false)
    }

    // Layer 19: Cozy Dim Overlay during sleeping hours (23:00–06:59)
    this.w.nightDim = createWidget(widget.FILL_RECT, {
      x: 0,
      y: 0,
      w: SCREEN_W,
      h: SCREEN_H,
      color: 0x050914,
      alpha: 56,
      show_level: N,
    })
    this.w.nightDim.setProperty(prop.VISIBLE, false)

    // Layer 20: Invisible touch hit-zones (Pip poke, bone feed, scene switch, fetch)
    this.w.hitPip = createWidget(widget.FILL_RECT, {
      x: PIP_HOME_X,
      y: PIP_HOME_Y,
      w: PIP_W,
      h: PIP_H,
      color: 0x000000,
      alpha: 0,
      show_level: N,
    })
    this.w.hitBone = createWidget(widget.FILL_RECT, {
      x: 68,
      y: 296,
      w: 72,
      h: 48,
      color: 0x000000,
      alpha: 0,
      show_level: N,
    })
    this.w.hitScene = createWidget(widget.FILL_RECT, {
      x: 206,
      y: 390,
      w: 54,
      h: 48,
      color: 0x000000,
      alpha: 0,
      show_level: N,
    })
    this.w.hitFetchL = createWidget(widget.FILL_RECT, {
      x: 62,
      y: 250,
      w: 68,
      h: 44,
      color: 0x000000,
      alpha: 0,
      show_level: N,
    })
    this.w.hitFetchR = createWidget(widget.FILL_RECT, {
      x: 292,
      y: 336,
      w: 62,
      h: 28,
      color: 0x000000,
      alpha: 0,
      show_level: N,
    })
    // Layer 20b: Album frame tap zone and gear button
    this.w.hitAlbum = createWidget(widget.FILL_RECT, {
      x: ALBUM_X,
      y: ALBUM_Y,
      w: ALBUM_W,
      h: ALBUM_H,
      color: 0x000000,
      alpha: 0,
      show_level: N,
    })
    this.w.hitGear = createWidget(widget.FILL_RECT, {
      x: GEAR_X - 10,
      y: GEAR_Y - 8,
      w: GEAR_W + 20,
      h: GEAR_H + 16,
      color: 0x000000,
      alpha: 0,
      show_level: N,
    })
    // Lifecycle delegate (fires on every screen wake & screen sleep!)
    this.w.delegate = createWidget(widget.WIDGET_DELEGATE, {
      resume_call: () => {
        this._handleWakeResume()
      },
      pause_call: () => {
        this._handlePause()
      },
    })

    this._createOverlayWidgets(N)
  },

  // -------------------------------------------------------------------------
  // Full-Screen Overlays (topmost NORMAL-only layers: photo viewer + settings)
  // -------------------------------------------------------------------------
  _createOverlayWidgets(N) {
    // --- A. Settings overlay ---
    this.w.settingsBackdrop = createWidget(widget.FILL_RECT, {
      x: 0,
      y: 0,
      w: SCREEN_W,
      h: SCREEN_H,
      color: 0x000000,
      alpha: SETTINGS_BACKDROP_ALPHA,
      show_level: N,
    })
    this.w.settingsBackdrop.setProperty(prop.VISIBLE, false)
    // Swallow backdrop taps so they never reach Pip / grass / fetch / album beneath
    this.w.settingsBackdrop.addEventListener(event.CLICK_UP, () => {
      if (this.overlayMode !== 'settings') return
    })

    this.w.settingsPanel = createWidget(widget.IMG, {
      x: SETTINGS_PANEL_X,
      y: SETTINGS_PANEL_Y,
      w: SETTINGS_PANEL_W,
      h: SETTINGS_PANEL_H,
      src: 'ui/settings/panel.png',
      show_level: N,
    })
    this.w.settingsPanel.setProperty(prop.VISIBLE, false)

    const title = SETTINGS_LABELS.title
    this.w.settingsTitle = createWidget(widget.IMG, {
      x: Math.round((SCREEN_W - title.w) / 2),
      y: SETTINGS_PANEL_Y + 14,
      w: title.w,
      h: title.h,
      src: title.src,
      show_level: N,
    })
    this.w.settingsTitle.setProperty(prop.VISIBLE, false)

    for (let i = 0; i < SETTING_ROWS.length; i++) {
      const row = SETTING_ROWS[i]
      const ry = SETTINGS_ROW_Y[i]
      const lbl = SETTINGS_LABELS[row.labelKey]
      const label = createWidget(widget.IMG, {
        x: SETTINGS_PANEL_X + 20,
        y: ry,
        w: lbl.w,
        h: lbl.h,
        src: lbl.src,
        show_level: N,
      })
      label.setProperty(prop.VISIBLE, false)
      this.w.settingsLabels.push(label)

      const def = SETTINGS_VALUES.heart_rate
      const value = createWidget(widget.IMG, {
        x: SETTINGS_PANEL_X + 20,
        y: ry + 15,
        w: def.w,
        h: def.h,
        src: def.src,
        show_level: N,
      })
      value.setProperty(prop.VISIBLE, false)
      this.w.settingsValues.push(value)

      const chevron = createWidget(widget.IMG, {
        x: SETTINGS_PANEL_X + SETTINGS_PANEL_W - 40,
        y: ry + 13,
        w: 12,
        h: 18,
        src: 'ui/settings/chevron.png',
        show_level: N,
      })
      chevron.setProperty(prop.VISIBLE, false)
      this.w.settingsChevrons.push(chevron)

      const hit = createWidget(widget.FILL_RECT, {
        x: SETTINGS_PANEL_X + 10,
        y: ry - 4,
        w: SETTINGS_PANEL_W - 20,
        h: SETTINGS_ROW_H,
        color: 0x000000,
        alpha: 0,
        show_level: N,
      })
      hit.setProperty(prop.VISIBLE, false)
      hit.addEventListener(event.CLICK_UP, () => {
        if (this.overlayMode !== 'settings') return
        this._cycleSetting(row.key)
      })
      this.w.settingsHits.push(hit)
    }

    this.w.settingsCloseBtn = createWidget(widget.IMG, {
      x: SETTINGS_CLOSE_X,
      y: SETTINGS_CLOSE_Y,
      w: SETTINGS_CLOSE_W,
      h: SETTINGS_CLOSE_H,
      src: 'ui/settings/close_btn.png',
      show_level: N,
    })
    this.w.settingsCloseBtn.setProperty(prop.VISIBLE, false)
    this.w.settingsCloseBtn.addEventListener(event.CLICK_UP, () => {
      if (this.overlayMode !== 'settings') return
      this._closeOverlays()
    })
    this.w.settingsHitClose = createWidget(widget.FILL_RECT, {
      x: SETTINGS_CLOSE_X,
      y: SETTINGS_CLOSE_Y,
      w: SETTINGS_CLOSE_W,
      h: SETTINGS_CLOSE_H,
      color: 0x000000,
      alpha: 0,
      show_level: N,
    })
    this.w.settingsHitClose.setProperty(prop.VISIBLE, false)
    this.w.settingsHitClose.addEventListener(event.CLICK_UP, () => {
      if (this.overlayMode !== 'settings') return
      this._closeOverlays()
    })

    // --- B. Tap-to-enlarge photo viewer ---
    this.w.zoomBackdrop = createWidget(widget.FILL_RECT, {
      x: 0,
      y: 0,
      w: SCREEN_W,
      h: SCREEN_H,
      color: 0x000000,
      alpha: ZOOM_BACKDROP_ALPHA,
      show_level: N,
    })
    this.w.zoomBackdrop.setProperty(prop.VISIBLE, false)
    this.w.zoomBackdrop.addEventListener(event.CLICK_UP, () => {
      if (this.overlayMode !== 'photo') return
      this._closeOverlays()
    })

    this.w.zoomPhoto = createWidget(widget.IMG, {
      x: ZOOM_PHOTO_X,
      y: ZOOM_PHOTO_Y,
      w: ZOOM_PHOTO_W,
      h: ZOOM_PHOTO_H,
      src: `photos/photo_${this.photoIndex}.png`,
      show_level: N,
    })
    this.w.zoomPhoto.setProperty(prop.VISIBLE, false)
    this.w.zoomPhoto.addEventListener(event.CLICK_UP, () => {
      if (this.overlayMode !== 'photo') return
      this._closeOverlays()
    })

    this.w.zoomFrame = createWidget(widget.IMG, {
      x: ZOOM_FRAME_X,
      y: ZOOM_FRAME_Y,
      w: ZOOM_FRAME_W,
      h: ZOOM_FRAME_H,
      src: 'ui/zoom_frame.png',
      show_level: N,
    })
    this.w.zoomFrame.setProperty(prop.VISIBLE, false)
    this.w.zoomFrame.addEventListener(event.CLICK_UP, () => {
      if (this.overlayMode !== 'photo') return
      this._closeOverlays()
    })

    this.w.zoomCloseBtn = createWidget(widget.IMG, {
      x: ZOOM_CLOSE_X,
      y: ZOOM_CLOSE_Y,
      w: ZOOM_CLOSE_SIZE,
      h: ZOOM_CLOSE_SIZE,
      src: 'ui/close_badge.png',
      show_level: N,
    })
    this.w.zoomCloseBtn.setProperty(prop.VISIBLE, false)
    this.w.zoomCloseBtn.addEventListener(event.CLICK_UP, () => {
      if (this.overlayMode !== 'photo') return
      this._closeOverlays()
    })
    this.w.zoomHitClose = createWidget(widget.FILL_RECT, {
      x: ZOOM_CLOSE_X - 6,
      y: ZOOM_CLOSE_Y - 6,
      w: ZOOM_CLOSE_SIZE + 12,
      h: ZOOM_CLOSE_SIZE + 12,
      color: 0x000000,
      alpha: 0,
      show_level: N,
    })
    this.w.zoomHitClose.setProperty(prop.VISIBLE, false)
    this.w.zoomHitClose.addEventListener(event.CLICK_UP, () => {
      if (this.overlayMode !== 'photo') return
      this._closeOverlays()
    })

    this.w.zoomPrevIcon = createWidget(widget.IMG, {
      x: 42,
      y: 220,
      w: 20,
      h: 28,
      src: 'ui/nav_prev.png',
      show_level: N,
    })
    this.w.zoomPrevIcon.setProperty(prop.VISIBLE, false)
    this.w.zoomNextIcon = createWidget(widget.IMG, {
      x: 404,
      y: 220,
      w: 20,
      h: 28,
      src: 'ui/nav_next.png',
      show_level: N,
    })
    this.w.zoomNextIcon.setProperty(prop.VISIBLE, false)

    this.w.zoomHitPrev = createWidget(widget.FILL_RECT, {
      x: 34,
      y: ZOOM_NAV_Y,
      w: ZOOM_NAV_W,
      h: ZOOM_NAV_H,
      color: 0x000000,
      alpha: 0,
      show_level: N,
    })
    this.w.zoomHitPrev.setProperty(prop.VISIBLE, false)
    this.w.zoomHitPrev.addEventListener(event.CLICK_UP, () => {
      if (this.overlayMode !== 'photo') return
      this._stepPhoto(-1)
    })
    this.w.zoomHitNext = createWidget(widget.FILL_RECT, {
      x: SCREEN_W - 34 - ZOOM_NAV_W,
      y: ZOOM_NAV_Y,
      w: ZOOM_NAV_W,
      h: ZOOM_NAV_H,
      color: 0x000000,
      alpha: 0,
      show_level: N,
    })
    this.w.zoomHitNext.setProperty(prop.VISIBLE, false)
    this.w.zoomHitNext.addEventListener(event.CLICK_UP, () => {
      if (this.overlayMode !== 'photo') return
      this._stepPhoto(1)
    })
  },

  _createAodWidgets() {
    const A = show_level.ONLY_AOD

    // Pure #000000 AMOLED background (all animations & album hidden on AOD!)
    createWidget(widget.FILL_RECT, {
      x: 0,
      y: 0,
      w: SCREEN_W,
      h: SCREEN_H,
      color: 0x000000,
      show_level: A,
    })
    for (let i = 0; i < 12; i++) {
      this.w.aodDateChars.push(
        createWidget(widget.IMG, {
          x: 138 + i * 18,
          y: 92,
          w: 15,
          h: 15,
          src: 'font/sm_aod_W.png',
          show_level: A,
        })
      )
    }
    for (let i = 0; i < 5; i++) {
      this.w.aodClockSlots.push(
        createWidget(widget.IMG, {
          x: 120 + i * 52,
          y: 128,
          w: 48,
          h: 56,
          src: 'font/clk_aod_0.png',
          show_level: A,
        })
      )
    }
    this.w.aodAmpm = createWidget(widget.IMG, {
      x: 378,
      y: 164,
      w: 48,
      h: 20,
      src: 'font/clk_aod_pm.png',
      show_level: A,
    })
    this.w.aodAmpm.setProperty(prop.VISIBLE, false)
    createWidget(widget.IMG, {
      x: 155,
      y: 208,
      w: PIP_W,
      h: PIP_H,
      src: 'sprites/pip_aod.png',
      show_level: A,
    })
  },

  // -------------------------------------------------------------------------
  // Touch Interactions & Gestures
  // -------------------------------------------------------------------------
  _bindEvents() {
    // Pip: short tap = poke, double tap / long press = belly rub, triple tap = trick
    this.w.hitPip.addEventListener(event.CLICK_DOWN, () => {
      if (this.overlayMode) return
      this._onPipDown()
    })
    this.w.hitPip.addEventListener(event.CLICK_UP, () => {
      if (this.overlayMode) return
      this._onPipUp()
    })

    this.w.hitBone.addEventListener(event.CLICK_UP, () => {
      if (this.overlayMode) return
      if (this.cachedInfo && this.cachedInfo.sleeping) {
        this._showSpeech('zzz', 1800)
        return
      }
      this.lastFedTs = Date.now()
      this._save(STORE_LAST_FED, this.lastFedTs)
      this._startReaction('feed', 4000, FEED_TICK_MS)
      this._showMoodSpeech()
    })

    this.w.hitFetchL.addEventListener(event.CLICK_UP, () => {
      if (this.overlayMode) return
      this._startFetch(-1)
    })
    this.w.hitFetchR.addEventListener(event.CLICK_UP, () => {
      if (this.overlayMode) return
      this._startFetch(1)
    })
    this.w.hitScene.addEventListener(event.CLICK_UP, () => {
      if (this.overlayMode) return
      const activeScene = this._getActiveScene(this.cachedInfo || this._getTimeInfo())
      const activeIndex = SCENES.indexOf(activeScene)
      const baseIndex = activeIndex >= 0 ? activeIndex : this.sceneIndex
      this.sceneIndex = (baseIndex + 1) % SCENES.length
      this.sceneMode = SCENES[this.sceneIndex]
      this._save(STORE_SCENE_IDX, this.sceneIndex)
      this._save(STORE_SCENE_MODE, this.sceneMode)
      this._syncAll()
    })

    // Tap the small Polaroid frame -> open the enlarged photo viewer
    this.w.hitAlbum.addEventListener(event.CLICK_UP, () => {
      if (this.overlayMode) return
      if (!this.albumOn) return
      this._openPhotoViewer()
    })

    // Tap the discreet gear -> open the in-face settings overlay
    this.w.hitGear.addEventListener(event.CLICK_UP, () => {
      if (this.overlayMode) return
      this._openSettings()
    })
  },

  // -------------------------------------------------------------------------
  // Overlays: Enlarged Photo Viewer & In-Face Settings Panel
  // -------------------------------------------------------------------------
  _applyAlbumState() {
    this.w.albumPhoto.setProperty(prop.VISIBLE, this.albumOn)
    this.w.hitAlbum.setProperty(prop.VISIBLE, this.albumOn)
  },

  _setVisible(list, visible) {
    for (let i = 0; i < list.length; i++) {
      list[i].setProperty(prop.VISIBLE, visible)
    }
  },

  _openPhotoViewer() {
    if (this.overlayMode || !this.albumOn) return
    this.overlayMode = 'photo'
    this.w.zoomPhoto.setProperty(prop.MORE, {
      src: `photos/photo_${this.photoIndex}.png`,
    })
    this.w.zoomBackdrop.setProperty(prop.VISIBLE, true)
    this.w.zoomPhoto.setProperty(prop.VISIBLE, true)
    this.w.zoomFrame.setProperty(prop.VISIBLE, true)
    this.w.zoomCloseBtn.setProperty(prop.VISIBLE, true)
    this.w.zoomHitClose.setProperty(prop.VISIBLE, true)
    this.w.zoomPrevIcon.setProperty(prop.VISIBLE, true)
    this.w.zoomNextIcon.setProperty(prop.VISIBLE, true)
    this.w.zoomHitPrev.setProperty(prop.VISIBLE, true)
    this.w.zoomHitNext.setProperty(prop.VISIBLE, true)
  },

  _stepPhoto(dir) {
    const total = Math.max(1, PHOTO_COUNT)
    this.photoIndex = (this.photoIndex + dir + total) % total
    this._save(STORE_PHOTO_IDX, this.photoIndex)
    this.w.zoomPhoto.setProperty(prop.SRC, `photos/photo_${this.photoIndex}.png`)
    this.w.albumPhoto.setProperty(prop.SRC, `photos/thumb_${this.photoIndex}.png`)
  },

  _openSettings() {
    if (this.overlayMode) return
    this.overlayMode = 'settings'
    this._refreshSettingsOverlay()
    this.w.settingsBackdrop.setProperty(prop.VISIBLE, true)
    this.w.settingsPanel.setProperty(prop.VISIBLE, true)
    this.w.settingsTitle.setProperty(prop.VISIBLE, true)
    this._setVisible(this.w.settingsLabels, true)
    this._setVisible(this.w.settingsValues, true)
    this._setVisible(this.w.settingsChevrons, true)
    this._setVisible(this.w.settingsHits, true)
    this.w.settingsCloseBtn.setProperty(prop.VISIBLE, true)
    this.w.settingsHitClose.setProperty(prop.VISIBLE, true)
  },

  _closeOverlays() {
    if (!this.w.zoomBackdrop) return
    const wasOpen = this.overlayMode
    this.overlayMode = null
    this.w.zoomBackdrop.setProperty(prop.VISIBLE, false)
    this.w.zoomPhoto.setProperty(prop.VISIBLE, false)
    this.w.zoomFrame.setProperty(prop.VISIBLE, false)
    this.w.zoomCloseBtn.setProperty(prop.VISIBLE, false)
    this.w.zoomHitClose.setProperty(prop.VISIBLE, false)
    this.w.zoomPrevIcon.setProperty(prop.VISIBLE, false)
    this.w.zoomNextIcon.setProperty(prop.VISIBLE, false)
    this.w.zoomHitPrev.setProperty(prop.VISIBLE, false)
    this.w.zoomHitNext.setProperty(prop.VISIBLE, false)

    this.w.settingsBackdrop.setProperty(prop.VISIBLE, false)
    this.w.settingsPanel.setProperty(prop.VISIBLE, false)
    this.w.settingsTitle.setProperty(prop.VISIBLE, false)
    this._setVisible(this.w.settingsLabels, false)
    this._setVisible(this.w.settingsValues, false)
    this._setVisible(this.w.settingsChevrons, false)
    this._setVisible(this.w.settingsHits, false)
    this.w.settingsCloseBtn.setProperty(prop.VISIBLE, false)
    this.w.settingsHitClose.setProperty(prop.VISIBLE, false)
    if (wasOpen === 'photo') {
      this.w.albumPhoto.setProperty(prop.SRC, `photos/thumb_${this.photoIndex}.png`)
    }
  },

  _refreshSettingsOverlay() {
    if (!this.w.settingsValues || !this.w.settingsValues.length) return
    const values = [
      SETTINGS_VALUES[STAT_META[this.leftStat].setting],
      SETTINGS_VALUES[STAT_META[this.rightStat].setting],
      SETTINGS_VALUES[this.albumOn ? 'on' : 'off'],
      SETTINGS_VALUES[this.sceneMode],
      SETTINGS_VALUES[this.officeEnabled ? 'office_auto' : 'vacation'],
    ]
    for (let i = 0; i < this.w.settingsValues.length; i++) {
      const v = values[i]
      this.w.settingsValues[i].setProperty(prop.MORE, {
        x: SETTINGS_PANEL_X + 20,
        y: SETTINGS_ROW_Y[i] + 15,
        w: v.w,
        h: v.h,
        src: v.src,
      })
    }
  },

  _cycleSetting(key) {
    if (key === 'left') {
      const idx = LEFT_STAT_OPTIONS.indexOf(this.leftStat)
      this.leftStat = LEFT_STAT_OPTIONS[(idx + 1) % LEFT_STAT_OPTIONS.length]
      this._save(STORE_LEFT_STAT, this.leftStat)
      this._syncSensorSubscriptions()
    } else if (key === 'right') {
      const idx = RIGHT_STAT_OPTIONS.indexOf(this.rightStat)
      this.rightStat = RIGHT_STAT_OPTIONS[(idx + 1) % RIGHT_STAT_OPTIONS.length]
      this._save(STORE_RIGHT_STAT, this.rightStat)
      this._syncSensorSubscriptions()
    } else if (key === 'album') {
      this.albumOn = !this.albumOn
      this._save(STORE_ALBUM_ON, this.albumOn ? '1' : '0')
      this._applyAlbumState()
    } else if (key === 'scene') {
      const idx = SCENE_MODES.indexOf(this.sceneMode)
      this.sceneMode = SCENE_MODES[(idx + 1) % SCENE_MODES.length]
      if (this.sceneMode !== 'auto') {
        this.sceneIndex = SCENES.indexOf(this.sceneMode)
        this._save(STORE_SCENE_IDX, this.sceneIndex)
      }
      this._save(STORE_SCENE_MODE, this.sceneMode)
      this._syncAll()
    } else if (key === 'office') {
      this.officeEnabled = !this.officeEnabled
      this._save(STORE_OFFICE_ON, this.officeEnabled ? '1' : '0')
      this._syncAll()
    }
    this._refreshSettingsOverlay()
    this._renderHud(this._getCurrentPalette())
  },

  _onPipDown() {
    if (this.overlayMode) return
    if (this.cachedInfo && this.cachedInfo.sleeping) return
    this.pipDownTs = Date.now()
    this.longPressFired = false
    if (this.pipDownTimer) clearTimeout(this.pipDownTimer)
    this.pipDownTimer = setTimeout(() => {
      this.pipDownTimer = null
      if (this.isPaused || !this.pipDownTs || this.longPressFired) return
      this.longPressFired = true
      this._startReaction('belly', 3500, REACTION_TICK_MS)
      this._showSpeech('petme', 2200)
    }, LONG_PRESS_MS)
  },

  _onPipUp() {
    this.pipDownTs = 0
    if (this.pipDownTimer) {
      clearTimeout(this.pipDownTimer)
      this.pipDownTimer = null
    }
    if (this.longPressFired) {
      this.longPressFired = false
      return
    }
    if (this.overlayMode) return
    const now = Date.now()
    if (this.cachedInfo && this.cachedInfo.sleeping) {
      this._showSpeech('zzz', 1800)
      return
    }
    if (now - this.lastPipTapTs <= TAP_CHAIN_MS) {
      this.pipTapChain++
    } else {
      this.pipTapChain = 1
    }
    this.lastPipTapTs = now
    if (this.pipTapChain === 1) {
      this.pokeCount++
      this._startReaction('poke', 3000, REACTION_TICK_MS)
      this._showMoodSpeech()
    } else if (this.pipTapChain === 2) {
      this._startReaction('belly', 3500, REACTION_TICK_MS)
      this._showSpeech('petme', 2200)
    } else if (this.pipTapChain >= 3) {
      this.pipTapChain = 0
      this._startReaction('trick', 1800, REACTION_TICK_MS)
      this._showSpeech('woof', 1500)
    }
  },

  _startReaction(mode, durationMs, tickMs) {
    if (mode !== 'fetch') this._stopFetchRenderLoop()
    this.reactionMode = mode
    this.reactionStartTick = this.tick
    this.reactionUntil = Date.now() + durationMs
    this.pipX = PIP_HOME_X
    this.pipY = PIP_HOME_Y
    this._startLoop(tickMs)
    this._renderPip()
  },

  _startFetch(dir) {
    if (this.cachedInfo && this.cachedInfo.sleeping) return
    this.fetchDir = dir
    this.fetchCount++
    this.fetchStartTs = Date.now()
    this._startReaction('fetch', 4800, REACTION_TICK_MS)
    this._startFetchRenderLoop()
  },

  _pickPhrase(pool) {
    return pool[Math.floor(Math.random() * pool.length)]
  },

  _showSpeech(slug, durationMs) {
    if (!BUBBLES[slug]) return
    this.speechSlug = slug
    this.speechUntil = Date.now() + durationMs
  },

  _showMoodSpeech() {
    const info = this.cachedInfo || this._getTimeInfo()
    let pool = PHRASES_NORMAL
    if (info.sleeping) pool = PHRASES_SLEEP
    else if (!this.isCharging && this.batteryValue < LOW_BATTERY_PCT) pool = PHRASES_LOW_BAT
    else if (this.hrExcited) pool = PHRASES_HIGH_HR
    this._showSpeech(this._pickPhrase(pool), 2200)
  },

  // -------------------------------------------------------------------------
  // Sensor Registry (only active stat sensors are instantiated & subscribed)
  // -------------------------------------------------------------------------
  _readSensorValue(key, sensor) {
    if (!sensor) return null
    try {
      if (key === 'hr') {
        return firstValidReading(
          sensor.getCurrent(),
          typeof sensor.getLast === 'function' ? sensor.getLast() : null
        )
      }
      if (key === 'stress' || key === 'spo2') {
        return firstValidReading(
          sensor.getCurrent(),
          typeof sensor.getLast === 'function' ? sensor.getLast() : null
        )
      }
      if (key === 'battery' || key === 'step' || key === 'calorie') {
        return extractReading(sensor.getCurrent())
      }
    } catch (e) {}
    return null
  },

  _ensureSensor(key) {
    if (this.sensors[key]) return this.sensors[key]
    const def = SENSOR_DEFS[key]
    if (!def || !def.Ctor) return null
    let inst = null
    try {
      inst = new def.Ctor()
    } catch (e) {
      return null
    }
    this.sensors[key] = inst
    const handler = () => this._onSensorValue(key, inst)
    this.sensorHandlers[key] = handler
    for (let i = 0; i < def.on.length; i++) {
      const fn = inst[def.on[i]]
      if (typeof fn === 'function') {
        try {
          fn.call(inst, handler)
        } catch (e) {}
        break
      }
    }
    this._onSensorValue(key, inst)
    return inst
  },

  _releaseSensor(key) {
    const inst = this.sensors[key]
    const handler = this.sensorHandlers[key]
    const def = SENSOR_DEFS[key]
    if (inst && handler && def) {
      for (let i = 0; i < def.off.length; i++) {
        const fn = inst[def.off[i]]
        if (typeof fn === 'function') {
          try {
            fn.call(inst, handler)
          } catch (e) {}
          break
        }
      }
    }
    delete this.sensors[key]
    delete this.sensorHandlers[key]
    if (key === 'hr') {
      this.hrSensor = null
      this.statValues.hr = null
    } else if (key === 'battery') {
      this.batterySensor = null
    } else if (key === 'step') {
      this.stepSensor = null
    } else if (key === 'weather') {
      this.weatherSensor = null
    }
  },

  _onSensorValue(key, sensor) {
    const pal = this._getCurrentPalette()
    if (key === 'hr') {
      const hr = this._readSensorValue('hr', sensor)
      this.statValues.hr = hr
      if (hr !== null) {
        this._updateHrState(hr)
      } else {
        this._renderHud(pal)
        this._renderPip()
      }
    } else if (key === 'battery') {
      const pct = this._readSensorValue('battery', sensor)
      if (pct !== null) {
        this._updateBatteryState(pct)
      } else {
        this.statValues.battery = null
        this._renderHud(pal)
      }
    } else if (key === 'step') {
      const steps = this._readSensorValue('step', sensor)
      if (steps !== null) {
        this.stepValue = steps
        this.statValues.steps = steps
        try {
          const tgt = sensor.getTarget()
          if (typeof tgt === 'number' && tgt > 0) this.stepTarget = tgt
        } catch (e) {}
        this._checkStepState()
      } else {
        this.statValues.steps = null
      }
      this._renderHud(pal)
    } else if (key === 'calorie' || key === 'stress' || key === 'spo2') {
      const statKey = key === 'calorie' ? 'calories' : key
      this.statValues[statKey] = this._readSensorValue(key, sensor)
      this._renderHud(pal)
    } else if (key === 'weather') {
      this._refreshWeather()
      this._syncAll()
    }
  },

  _syncSensorSubscriptions() {
    // Core sensors power existing Pip behaviors (excited HR, droopy/charge, steps, outfits)
    for (let i = 0; i < CORE_SENSORS.length; i++) {
      this._ensureSensor(CORE_SENSORS[i])
    }
    const shown = [this.leftStat, this.rightStat]
    const needs = { calorie: false, stress: false, spo2: false, step: false }
    for (let i = 0; i < shown.length; i++) {
      if (shown[i] === 'calories') needs.calorie = true
      else if (shown[i] === 'stress') needs.stress = true
      else if (shown[i] === 'spo2') needs.spo2 = true
      else if (shown[i] === 'steps') needs.step = true
    }
    if (needs.calorie) this._ensureSensor('calorie')
    if (needs.stress) this._ensureSensor('stress')
    if (needs.spo2) this._ensureSensor('spo2')
    // Release optional sensors that are no longer displayed (e.g. Calorie/Stress/SpO2)
    const optional = ['calorie', 'stress', 'spo2']
    for (let i = 0; i < optional.length; i++) {
      const k = optional[i]
      const statKey = k === 'calorie' ? 'calories' : k
      if (!needs[k] && this.sensors[k]) {
        this._releaseSensor(k)
        this.statValues[statKey] = null
      } else if (!needs[k]) {
        this.statValues[statKey] = null
      }
    }
    this.hrSensor = this.sensors.hr || null
    this.batterySensor = this.sensors.battery || null
    this.stepSensor = this.sensors.step || null
    this.weatherSensor = this.sensors.weather || null

    if (!this.minuteTickBound) {
      this.minuteTickBound = true
      this._onMinuteTick = () => {
        this._refreshWeather()
        this._checkStepState()
        this._syncAll()
        this._checkMorningStretch()
      }
      try {
        this.timeSensor.onPerMinute(this._onMinuteTick)
      } catch (e) {}
    }
  },

  _releaseAllSensors() {
    const keys = Object.keys(this.sensors)
    for (let i = 0; i < keys.length; i++) {
      this._releaseSensor(keys[i])
    }
    try {
      if (this._onMinuteTick && this.timeSensor.offPerMinute) {
        this.timeSensor.offPerMinute(this._onMinuteTick)
      }
    } catch (e) {}
    this._onMinuteTick = null
    this.minuteTickBound = false
  },

  _dateKey(info) {
    const mm = info.month < 10 ? `0${info.month}` : `${info.month}`
    const dd = info.day < 10 ? `0${info.day}` : `${info.day}`
    return `${info.year}${mm}${dd}`
  },

  _probeCharging() {
    if (!this.batterySensor) return false
    const names = ['isCharging', 'getChargingStatus', 'getStatus', 'getChargeState']
    for (let i = 0; i < names.length; i++) {
      const fn = this.batterySensor[names[i]]
      if (typeof fn !== 'function') continue
      try {
        const v = fn.call(this.batterySensor)
        if (v === true || v === 1 || v === 'charging') return true
        if (v && typeof v === 'object') {
          if (v.charging === true || v.isCharging === true || v.status === 'charging') return true
        }
      } catch (e) {}
    }
    return false
  },

  _updateBatteryState(pct) {
    if (typeof pct !== 'number' || isNaN(pct)) return
    const rising = this.batteryInit && pct > this.batteryValue
    this.batteryValue = pct
    this.batteryInit = true
    this.statValues.battery = Math.round(pct)
    if (rising) {
      this.chargeUntil = Date.now() + CHARGE_HOLD_MS
    }
    this.isCharging = this.chargeUntil > Date.now() || this._probeCharging()
    this._renderHud(this._getCurrentPalette())
    const info = this.cachedInfo || this._getTimeInfo()
    this._renderBatteryOverlays(info)
    this._renderPip(info)
  },

  _refreshWeather() {
    if (!this.weatherSensor) {
      this.weatherKind = null
      this.weatherTemp = null
      this.weatherCity = ''
      this.statValues.weather = null
      return
    }
    let idx = null
    let high = null
    let low = null
    let current = null
    let city = this.weatherCity
    const pickTemp = (obj) => {
      if (typeof obj.current === 'number') return obj.current
      if (typeof obj.temp === 'number') return obj.temp
      if (typeof obj.temperature === 'number') return obj.temperature
      return null
    }
    try {
      if (typeof this.weatherSensor.getForecast === 'function') {
        const f = this.weatherSensor.getForecast()
        if (f && typeof f.cityName === 'string' && f.cityName.trim()) city = f.cityName
        const item = f && f.forecastData && f.forecastData.data && f.forecastData.data[0]
        if (item) {
          idx = typeof item.index === 'number' ? item.index : null
          high = typeof item.high === 'number' ? item.high : null
          low = typeof item.low === 'number' ? item.low : null
          current = pickTemp(item)
        }
      }
    } catch (e) {}
    if (current === null && idx === null && high === null && low === null) {
      try {
        if (typeof this.weatherSensor.getCurrent === 'function') {
          const cur = this.weatherSensor.getCurrent()
          if (typeof cur === 'number') idx = cur
          else if (cur && typeof cur === 'object') {
            if (typeof cur.cityName === 'string' && cur.cityName.trim()) city = cur.cityName
            idx = typeof cur.index === 'number' ? cur.index : (typeof cur.condition === 'number' ? cur.condition : null)
            high = typeof cur.high === 'number' ? cur.high : (typeof cur.temp === 'number' ? cur.temp : null)
            low = typeof cur.low === 'number' ? cur.low : null
            current = pickTemp(cur)
          }
        }
      } catch (e) {}
    }
    this.weatherCity = city
    // Temperature used by the configurable Weather stat (safe fallback when absent)
    if (current === null && high !== null && low !== null) current = Math.round((high + low) / 2)
    else if (current === null && high !== null) current = high
    this.weatherTemp = typeof current === 'number' && !isNaN(current) ? Math.round(current) : null
    this.statValues.weather = this.weatherTemp

    if (idx === null && high === null && low === null) {
      this.weatherKind = null
      return
    }
    if (idx !== null && WEATHER_RAIN.indexOf(idx) >= 0) this.weatherKind = 'rain'
    else if (idx !== null && WEATHER_SNOW.indexOf(idx) >= 0) this.weatherKind = 'cold'
    else if ((high !== null && high <= 14) || (low !== null && low <= 8)) this.weatherKind = 'cold'
    else if (idx !== null && WEATHER_SUNNY.indexOf(idx) >= 0) this.weatherKind = 'sunny'
    else if (high !== null && high >= 28) this.weatherKind = 'sunny'
    else this.weatherKind = null
  },

  _checkStepState() {
    const info = this.cachedInfo || this._getTimeInfo()
    const day = this._dateKey(info)
    if (this.stepDay !== day) {
      this.stepDay = day
      this.stepMilestone = -1
      this._save(STORE_STEP_DAY, day)
      this._save(STORE_STEP_MILESTONE, -1)
    }
    const thresholds = this.stepTarget > 0
      ? STEP_MILESTONE_RATIOS.map(r => Math.round(this.stepTarget * r))
      : STEP_ABSOLUTE_MILESTONES
    let reached = -1
    for (let i = 0; i < thresholds.length; i++) {
      if (this.stepValue >= thresholds[i] && thresholds[i] > 0) reached = i
    }
    if (reached > this.stepMilestone) {
      this.stepMilestone = reached
      this._save(STORE_STEP_MILESTONE, reached)
      const now = Date.now()
      if (!info.sleeping && !this.reactionMode && !this.hrExcited && now - this.lastCelebrateTs > 30000) {
        this.lastCelebrateTs = now
        this._startReaction('celebrate', 4200, REACTION_TICK_MS)
      }
    }
  },

  _checkMorningStretch() {
    const info = this.cachedInfo || this._getTimeInfo()
    if (info.sleeping) return
    const inWindow = info.hour === STRETCH_START_HOUR ||
      (info.hour === STRETCH_END_HOUR && info.minute < STRETCH_END_MINUTE)
    const day = this._dateKey(info)
    if (!inWindow || this.stretchDay === day || this.reactionMode || this.hrExcited) return
    this.stretchDay = day
    this._save(STORE_STRETCH_DAY, day)
    this._startReaction('stretch', 2700, IDLE_TICK_MS)
  },

  _updateHrState(bpm) {
    this.hrValue = Math.round(bpm)
    this.statValues.hr = this.hrValue
    if (!this.hrExcited && this.hrValue >= HR_EXCITED_ON) {
      this.hrExcited = true
    } else if (this.hrExcited && this.hrValue < HR_EXCITED_OFF) {
      this.hrExcited = false
    }
    this._renderHud(this._getCurrentPalette())
    this._renderPip()
  },

  // -------------------------------------------------------------------------
  // Main scene loop; fetch uses a short, faster Pip-only render loop.
  // -------------------------------------------------------------------------
  _startLoop(ms) {
    if (this.isPaused) return
    if (this.animTimer && this.tickMs === ms) return
    if (this.animTimer) {
      clearInterval(this.animTimer)
      this.animTimer = null
    }
    this.tickMs = ms
    this.animTimer = setInterval(() => {
      if (this.isPaused) return
      this.tick++
      this._stepAnimations()
    }, ms)
  },

  _stopTimers() {
    if (this.animTimer) {
      clearInterval(this.animTimer)
      this.animTimer = null
    }
    this._stopFetchRenderLoop()
    if (this.pipDownTimer) {
      clearTimeout(this.pipDownTimer)
      this.pipDownTimer = null
    }
    this.pipDownTs = 0
    this.longPressFired = false
  },

  _startFetchRenderLoop() {
    if (this.fetchRenderTimer || this.reactionMode !== 'fetch') return
    this.fetchRenderTimer = setInterval(() => {
      if (this.isPaused || this.reactionMode !== 'fetch') {
        this._stopFetchRenderLoop()
        return
      }
      this._renderPip()
    }, FETCH_RENDER_MS)
  },

  _stopFetchRenderLoop() {
    if (!this.fetchRenderTimer) return
    clearInterval(this.fetchRenderTimer)
    this.fetchRenderTimer = null
  },

  _stepAnimations() {
    const info = this.cachedInfo || this._getTimeInfo()
    const isNight = info.phase === 'night'
    const sceneName = this._getActiveScene(info)
    const isOffice = sceneName === 'office'
    const now = Date.now()

    // 1. Drift clouds at different speeds & wrap around cleanly!
    if (!isNight && !isOffice) {
      this.cloudPos.lg += 2
      if (this.cloudPos.lg > SCREEN_W + 10) this.cloudPos.lg = -92
      this.cloudPos.md += 3
      if (this.cloudPos.md > SCREEN_W + 10) this.cloudPos.md = -80
      this.cloudPos.sm += 4
      if (this.cloudPos.sm > SCREEN_W + 10) this.cloudPos.sm = -64

      this.w.cloudLg.setProperty(prop.X, this.cloudPos.lg)
      this.w.cloudMd.setProperty(prop.X, this.cloudPos.md)
      this.w.cloudSm.setProperty(prop.X, this.cloudPos.sm)
    } else if (isNight && !isOffice) {
      // Twinkling night stars (3 frames)
      this.w.stars.setProperty(prop.SRC, `sprites/stars_${this.tick % 3}.png`)
      // Gentle night fireflies drift (3 frames)
      this.w.fireflies.setProperty(prop.SRC, `sprites/fireflies_${this.tick % 3}.png`)
    }

    // 2. Animated Beach Waves (3 frames)
    if (sceneName === 'beach') {
      this.w.waves.setProperty(prop.SRC, `sprites/wave_${this.tick % 3}.png`)
    }

    // 3. Animated Campfire flicker (2 frames)
    if (sceneName === 'camp') {
      this.w.campfire.setProperty(prop.SRC, `sprites/campfire_${Math.floor(this.tick / 2) % 2}.png`)
    }

    // 4. Scene-aware holiday props and the office paper-plane moment
    this._syncSeasonalScene(info, sceneName)
    if (info.holidays.isChristmas) {
      const frame = Math.floor(this.tick / 2) % 2
      const tree = sceneName === 'beach'
        ? 'sprites/holiday_palm_tree.png'
        : `sprites/holiday_tree_${frame}.png`
      this.w.xmasTree.setProperty(prop.SRC, tree)
    }
    if (info.holidays.isRamadan) {
      const swayX = RAMADAN_LANTERN.x + Math.round(Math.sin(this.tick * 0.45))
      this.w.ramadanLantern.setProperty(prop.MORE, {
        x: swayX,
        src: `sprites/holiday_ramadan_${Math.floor(this.tick / 2) % 2}.png`,
      })
    }
    if (info.holidays.isEid) {
      this.w.eidBanner.setProperty(prop.SRC, `sprites/holiday_eid_banner_${Math.floor(this.tick / 2) % 2}.png`)
    }
    if (info.holidays.isEidAdha) {
      this.sheepX += this.sheepDir * 2
      const range = SCENE_DECOR[sceneName].sheep
      if (this.sheepX > range.max) this.sheepDir = -1
      if (this.sheepX < range.min) this.sheepDir = 1
      this.w.eidSheep.setProperty(prop.MORE, {
        x: this.sheepX,
        y: range.y,
        w: range.w,
        h: range.h,
        src: `sprites/eid_sheep_${this.tick % 2}.png`,
      })
    }
    if (isOffice) {
      if (!this.officeWasActive) {
        this.officeWasActive = true
        this.nextOfficePlaneTs = now + 12000
      }
      if (this.officePlaneStart && now - this.officePlaneStart >= 5000) {
        this.officePlaneStart = 0
        this.nextOfficePlaneTs = now + 45000 + Math.floor(Math.random() * 15000)
      }
      if (!this.officePlaneStart && now >= this.nextOfficePlaneTs) this.officePlaneStart = now
      if (this.officePlaneStart) {
        const progress = Math.min(1, (now - this.officePlaneStart) / 5000)
        this.w.officePlane.setProperty(prop.MORE, {
          x: Math.round(-48 + progress * 560),
          y: 180 + Math.round(Math.sin(progress * Math.PI * 3) * 8),
          src: `sprites/paper_plane_${this.tick % 2}.png`,
        })
        this.w.officePlane.setProperty(prop.VISIBLE, true)
      } else {
        this.w.officePlane.setProperty(prop.VISIBLE, false)
      }
    } else {
      this.officeWasActive = false
      this.officePlaneStart = 0
      this.w.officePlane.setProperty(prop.VISIBLE, false)
    }

    // 5. Full-screen FX: holiday snow/party > step celebration > pixel rain
    // NOTE: prop.VISIBLE must be set on its own — it is ignored inside prop.MORE.
    let fxSrc = null
    if (info.holidays.isNewYear && !isOffice) {
      fxSrc = `sprites/fireworks_${this.tick % 3}.png`
    } else if (info.holidays.isChristmas && !isOffice) {
      fxSrc = `sprites/snow_${this.tick % 3}.png`
    } else if (info.holidays.isBirthday) {
      fxSrc = `sprites/confetti_${Math.floor(this.tick / 2) % 2}.png`
    } else if (this.reactionMode === 'celebrate') {
      fxSrc = `sprites/confetti_${this.tick % 3}.png`
    } else if (this.weatherKind === 'rain' && !isOffice) {
      fxSrc = `sprites/rain_${this.tick % 3}.png`
    }
    if (fxSrc) {
      this.w.weatherFx.setProperty(prop.MORE, { src: fxSrc })
      this.w.weatherFx.setProperty(prop.VISIBLE, true)
    } else {
      this.w.weatherFx.setProperty(prop.VISIBLE, false)
    }

    // 6. Expire reactions & sensor holds.
    if (this.reactionMode && now >= this.reactionUntil) {
      this.reactionMode = null
      this.pipX = PIP_HOME_X
      this.pipY = PIP_HOME_Y
      this.microMode = null
      this._startLoop(IDLE_TICK_MS)
    }
    if (this.chargeUntil && now >= this.chargeUntil && !this._probeCharging()) {
      this.chargeUntil = 0
      this.isCharging = false
    }
    if (this.microMode && now >= this.microUntil) {
      this.microMode = null
    }
    this._maybeStartMicro(now, info)

    // 7. Pip animation, fetch/butterfly props, speech bubbles & overlays
    if (this.reactionMode !== 'fetch') this._renderPip(info)
  },

  _maybeStartMicro(now, info) {
    if (info.sleeping || this.reactionMode || this.hrExcited || this.isCharging ||
        this.batteryValue < LOW_BATTERY_PCT) {
      return
    }
    if (now >= this.nextButterflyTs) {
      this.microMode = 'butterfly'
      this.microStartTs = now
      this.microUntil = now + 5200
      this.nextButterflyTs = now + MICRO_MIN_MS + Math.floor(Math.random() * (MICRO_MAX_MS - MICRO_MIN_MS))
      return
    }
    if (now >= this.nextMicroTs && !this.microMode) {
      const kinds = ['tilt', 'scratch', 'sneeze']
      this.microMode = kinds[Math.floor(Math.random() * kinds.length)]
      this.microStartTs = now
      this.microUntil = now + 1100
      this.nextMicroTs = now + 9000 + Math.floor(Math.random() * 11000)
    }
  },

  // -------------------------------------------------------------------------
  // Full Sync Pipeline
  // -------------------------------------------------------------------------
  _getTimeInfo() {
    const year = this.timeSensor.getFullYear()
    const month = this.timeSensor.getMonth()
    const day = this.timeSensor.getDate()
    const weekday = this.timeSensor.getDay()
    const hour = this.timeSensor.getHours()
    const minute = this.timeSensor.getMinutes()
    const phase = getSkyPhase(year, month, day, hour, minute)
    const holidays = getHolidayFlags(year, month, day)
    const sleeping = isSleepHour(hour)
    return { year, month, day, weekday, hour, minute, phase, holidays, sleeping }
  },

  _getCurrentPalette() {
    const info = this.cachedInfo || this._getTimeInfo()
    if (this._getActiveScene(info) === 'office') return 'day'
    if (info.phase === 'night') return 'night'
    if (info.phase === 'sunset') return 'sunset'
    if (info.phase === 'sunrise') return 'sunrise'
    return 'day'
  },

  _getActiveScene(info) {
    if (isOfficeHours(info, this.officeEnabled)) return 'office'
    if (this.sceneMode === 'auto') return isBeachCity(this.weatherCity) ? 'beach' : 'meadow'
    return this.sceneMode
  },

  _syncSeasonalScene(info, sceneName) {
    const layout = SCENE_DECOR[sceneName]
    if (this.decorScene !== sceneName) {
      this.decorScene = sceneName
      this.sheepX = layout.sheep.x
      this.sheepDir = 1
      this.w.xmasTree.setProperty(prop.MORE, { ...layout.tree })
      this.w.beachPalm.setProperty(prop.MORE, {
        ...layout.tree,
        src: 'sprites/holiday_palm_tree.png',
      })
      this.w.ramadanLantern.setProperty(prop.MORE, { ...RAMADAN_LANTERN })
      this.w.eidBanner.setProperty(prop.MORE, {
        x: layout.banner.x,
        y: layout.banner.y,
      })
      this.w.eidSheep.setProperty(prop.MORE, {
        x: this.sheepX,
        y: layout.sheep.y,
      })
    }
    this._renderHolidayProps(info, sceneName)
  },

  _renderHolidayProps(info, sceneName) {
    const props = holidayPropsFor(info.holidays, sceneName, this.tick / 3)
    this.w.holidayProps.forEach((node, index) => {
      const item = props[index]
      if (item) {
        node.setProperty(prop.MORE, item)
        node.setProperty(prop.VISIBLE, true)
      } else {
        node.setProperty(prop.VISIBLE, false)
      }
    })
  },

  _syncAll() {
    const info = this._getTimeInfo()
    this.cachedInfo = info
    this._refreshWeather()
    const pal = this._getCurrentPalette()
    const sceneName = this._getActiveScene(info)
    const isOffice = sceneName === 'office'
    const isNight = info.phase === 'night'
    const moon = moonPhaseIndex(info.year, info.month, info.day)
    this._syncSeasonalScene(info, sceneName)

    // Layered sky & ground (snow ground on Meadow during Christmas!)
    const groundScene = (info.holidays.isChristmas && sceneName === 'meadow')
      ? 'snow'
      : (isOffice ? SCENES[this.sceneIndex] : sceneName)
    this.w.sky.setProperty(prop.SRC, isOffice ? 'bg/office.png' : `bg/sky_${info.phase}.png`)
    this.w.ground.setProperty(prop.SRC, `bg/ground_${groundScene}_${info.phase}.png`)
    this.w.ground.setProperty(prop.VISIBLE, !isOffice)

    // Clouds vs Stars + Fireflies
    this.w.cloudLg.setProperty(prop.VISIBLE, !isNight && !isOffice)
    this.w.cloudMd.setProperty(prop.VISIBLE, !isNight && !isOffice)
    this.w.cloudSm.setProperty(prop.VISIBLE, !isNight && !isOffice)
    this.w.stars.setProperty(prop.VISIBLE, isNight && !isOffice)
    this.w.fireflies.setProperty(prop.VISIBLE, isNight && !isOffice)
    this.w.celestial.setProperty(prop.VISIBLE, !isOffice && (!isNight || moon !== 0))

    // Scene-specific animated overlays
    this.w.waves.setProperty(prop.VISIBLE, sceneName === 'beach')
    this.w.campfire.setProperty(prop.VISIBLE, sceneName === 'camp')

    // Arcing Sun / Crescent Moon
    const pos = this._getCelestialPos(info.hour, info.minute, isNight)
    this.w.celestial.setProperty(prop.MORE, {
      x: pos.x,
      y: pos.y,
      w: isNight ? 52 : 60,
      h: isNight ? 52 : 60,
      src: isNight ? `sprites/moon_${moon}.png` : 'sprites/sun.png',
    })

    // Holiday visibility
    this.w.treatBone.setProperty(prop.MORE, info.holidays.isEidAdha
      ? { x: 30, y: 292 }
      : { x: 84, y: 308 })
    this.w.xmasTree.setProperty(
      prop.VISIBLE,
      info.holidays.isChristmas && sceneName !== 'beach',
    )
    this.w.beachPalm.setProperty(prop.VISIBLE, sceneName === 'beach')
    this.w.ramadanLantern.setProperty(prop.VISIBLE, info.holidays.isRamadan)
    this.w.eidBanner.setProperty(prop.VISIBLE, info.holidays.isEid)
    this.w.eidSheep.setProperty(prop.VISIBLE, info.holidays.isEidAdha)
    this.w.weatherFx.setProperty(
      prop.VISIBLE,
      ((info.holidays.isNewYear && !isOffice) ||
      (info.holidays.isChristmas && !isOffice) || info.holidays.isBirthday ||
      this.reactionMode === 'celebrate' || (this.weatherKind === 'rain' && !isOffice))
    )

    // Scene switcher corner icon
    this.w.sceneBtn.setProperty(prop.SRC, `ui/scene_${sceneName}.png`)

    // Cozy dim during sleeping hours (23:00–06:59)
    this.w.nightDim.setProperty(prop.VISIBLE, info.sleeping)

    // Update tilted Polaroid photo (crisp thumbnail, cycles strictly on wake!)
    this.w.albumPhoto.setProperty(prop.SRC, `photos/thumb_${this.photoIndex}.png`)
    this._applyAlbumState()

    this._renderDate(info, pal)
    this._renderDateAod(info)
    this._renderClock(info, pal)
    this._renderClockAod(info)
    this._renderHud(pal)
    this._renderPip(info)
  },

  _getCelestialPos(hour, minute, isNight) {
    const mins = hour * 60 + minute
    if (!isNight) {
      const t = Math.max(0, Math.min(1, (mins - 330) / (1170 - 330)))
      const x = t < 0.55 ? Math.round(58 + t * 36) : Math.round(332 + (t - 0.55) * 40)
      const y = Math.round(112 - Math.sin(t * Math.PI) * 28)
      return { x, y }
    }
    const nm = mins >= 1170 ? (mins - 1170) : (mins + 270)
    const t = Math.max(0, Math.min(1, nm / 600))
    return {
      x: Math.round(64 + Math.sin(t * Math.PI * 0.6) * 28),
      y: Math.round(108 - Math.sin(t * Math.PI) * 20),
    }
  },

  _measureSmallString(str) {
    let w = 0
    for (let i = 0; i < str.length; i++) {
      const ch = str[i]
      if (ch === ' ') w += 12
      else if (ch === '•' || ch === 'I') w += 13
      else w += 18
    }
    return Math.max(0, w - 3)
  },

  _renderDateRow(slots, info, pal, yTop) {
    const dName = DAY_NAMES[(info.weekday - 1 + 7) % 7]
    const mName = MONTH_NAMES[(info.month - 1 + 12) % 12]
    const dayStr = info.day < 10 ? `0${info.day}` : `${info.day}`
    const str = `${dName} • ${mName} ${dayStr}`
    let cx = Math.round((SCREEN_W - this._measureSmallString(str)) / 2)

    for (let i = 0; i < slots.length; i++) {
      const slot = slots[i]
      if (i >= str.length || str[i] === ' ') {
        slot.setProperty(prop.VISIBLE, false)
        if (i < str.length && str[i] === ' ') cx += 12
        continue
      }
      const ch = str[i]
      slot.setProperty(prop.MORE, {
        x: cx,
        y: yTop,
        w: 15,
        h: 15,
        src: `font/sm_${pal}_${charToGlyphKey(ch)}.png`,
      })
      slot.setProperty(prop.VISIBLE, true)
      cx += (ch === '•' || ch === 'I') ? 13 : 18
    }
  },

  _renderDate(info, pal) {
    this._renderDateRow(this.w.dateChars, info, pal, 70)
  },

  _renderDateAod(info) {
    this._renderDateRow(this.w.aodDateChars, info, 'aod', 92)
  },

  _formatClock(info) {
    const is12 = use12HourFormat(this.timeSensor)
    let h = info.hour
    let suffix = null
    if (is12) {
      suffix = h >= 12 ? 'pm' : 'am'
      h = h % 12
      if (h === 0) h = 12
    }
    const hStr = is12 ? `${h}` : (h < 10 ? `0${h}` : `${h}`)
    const mStr = info.minute < 10 ? `0${info.minute}` : `${info.minute}`
    return { text: `${hStr}:${mStr}`, suffix }
  },

  _renderClockGroup(slots, ampmWidget, info, pal, yTop) {
    const { text, suffix } = this._formatClock(info)
    let totalW = 0
    for (let i = 0; i < text.length; i++) totalW += (text[i] === ':' ? 24 : 56)
    if (suffix) totalW += 50

    let cx = Math.round((SCREEN_W - totalW) / 2)
    for (let i = 0; i < slots.length; i++) {
      const slot = slots[i]
      if (i >= text.length) {
        slot.setProperty(prop.VISIBLE, false)
        continue
      }
      const ch = text[i]
      const isColon = ch === ':'
      const w = isColon ? 16 : 48
      slot.setProperty(prop.MORE, {
        x: cx,
        y: yTop,
        w,
        h: 56,
        src: `font/clk_${pal}_${isColon ? 'colon' : ch}.png`,
      })
      slot.setProperty(prop.VISIBLE, true)
      cx += w + 8
    }

    if (suffix) {
      ampmWidget.setProperty(prop.MORE, {
        x: cx - 2,
        y: yTop + 36,
        w: 48,
        h: 20,
        src: `font/clk_${pal}_${suffix}.png`,
      })
      ampmWidget.setProperty(prop.VISIBLE, true)
    } else {
      ampmWidget.setProperty(prop.VISIBLE, false)
    }
  },

  _renderClock(info, pal) {
    this._renderClockGroup(this.w.clockSlots, this.w.ampm, info, pal, 108)
  },

  _renderClockAod(info) {
    this._renderClockGroup(this.w.aodClockSlots, this.w.aodAmpm, info, 'aod', 128)
  },

  _getHappiness() {
    let score = 55
    const now = Date.now()
    if (this.lastFedTs > 0) {
      const hrs = (now - this.lastFedTs) / 3600000
      if (hrs < 2) score += 25
      else if (hrs < 6) score += 18
      else if (hrs < 12) score += 10
      else if (hrs < 24) score += 5
      else score -= 5
    } else {
      score -= 10
    }
    score += Math.min(15, this.pokeCount * 3)
    const steps = typeof this.statValues.steps === 'number' ? this.statValues.steps : this.stepValue
    if (typeof steps === 'number' && steps > 0) {
      score += Math.min(10, Math.floor(steps / 1000))
    }
    const bat = typeof this.statValues.battery === 'number' ? this.statValues.battery : this.batteryValue
    if (typeof bat === 'number') {
      if (bat < LOW_BATTERY_PCT) score -= 10
      else if (bat < 40) score -= 4
    }
    return Math.max(0, Math.min(100, Math.round(score)))
  },

  _formatStatValue(stat) {
    const num = (v, minVal) => {
      if (typeof v === 'number' && !isNaN(v) && v >= minVal) return `${Math.round(v)}`
      return '--'
    }
    if (stat === 'hr') return num(this.statValues.hr, 1)
    if (stat === 'steps') return num(this.statValues.steps, 0)
    if (stat === 'calories') return num(this.statValues.calories, 0)
    if (stat === 'stress') return num(this.statValues.stress, 1)
    if (stat === 'spo2') return num(this.statValues.spo2, 1)
    if (stat === 'battery') return num(this.statValues.battery, 0)
    if (stat === 'weather') {
      const t = this.statValues.weather
      if (typeof t === 'number' && !isNaN(t)) return `${Math.round(t)}`
      return '--'
    }
    if (stat === 'tz_mtl') {
      const mtl = getMontrealTime(Date.now())
      if (!mtl) return '--'
      let h = mtl.hour
      let hStr
      if (use12HourFormat(this.timeSensor)) {
        h = h % 12
        if (h === 0) h = 12
        hStr = `${h}`
      } else {
        hStr = h < 10 ? `0${h}` : `${h}`
      }
      const mStr = mtl.minute < 10 ? `0${mtl.minute}` : `${mtl.minute}`
      return `${hStr}:${mStr}`
    }
    if (stat === 'happiness') return `${this._getHappiness()}%`
    return '--'
  },

  _renderStatSlot(side, stat, hudPal) {
    const meta = STAT_META[stat]
    if (!meta) return
    const isLeft = side === 'left'
    const icon = isLeft ? this.w.leftIcon : this.w.rightIcon
    const label = isLeft ? this.w.leftLabel : this.w.rightLabel
    const digits = isLeft ? this.w.leftDigits : this.w.rightDigits
    const iconX = isLeft ? STAT_LEFT_ICON_X : STAT_RIGHT_ICON_X
    const digitsX = isLeft ? STAT_LEFT_DIGITS_X : STAT_RIGHT_DIGITS_X

    icon.setProperty(prop.MORE, {
      x: iconX,
      y: STAT_ICON_Y,
      w: STAT_ICON_W,
      h: STAT_ICON_H,
      src: `ui/stat_${hudPal}_${meta.icon}.png`,
    })
    icon.setProperty(prop.VISIBLE, true)

    let text = this._formatStatValue(stat)
    if (text.length > digits.length) text = text.slice(0, digits.length)
    let cx = digitsX
    for (let i = 0; i < digits.length; i++) {
      const slot = digits[i]
      if (i >= text.length) {
        slot.setProperty(prop.VISIBLE, false)
        continue
      }
      const ch = text[i]
      const glyphW = ch === ':' ? 9 : 15
      slot.setProperty(prop.MORE, {
        x: cx,
        y: STAT_DIGITS_Y,
        w: glyphW,
        h: STAT_DIGIT_SIZE,
        src: `font/sm_${hudPal}_${charToGlyphKey(ch)}.png`,
      })
      slot.setProperty(prop.VISIBLE, true)
      cx += glyphW
    }

    const lbl = STAT_LABELS[`${hudPal}:${meta.label}`]
    if (lbl) {
      label.setProperty(prop.MORE, {
        x: cx + STAT_LABEL_GAP,
        y: STAT_LABEL_Y,
        w: lbl.w,
        h: lbl.h,
        src: lbl.src,
      })
      label.setProperty(prop.VISIBLE, true)
    } else {
      label.setProperty(prop.VISIBLE, false)
    }
  },

  _renderHud(pal) {
    // The HUD sits over the ground layer, not the sky: on bright golden beach
    // sand during sunrise/sunset, keep navy for contrast; on darker grass use cream.
    const hudPal = (pal === 'sunrise' || pal === 'sunset') && this._getActiveScene(info) === 'beach'
      ? 'day'
      : pal
    const fgHex = hudPal === 'night' ? 0xFFFFFF
      : (hudPal === 'sunset' ? 0xFFE8C2 : (hudPal === 'sunrise' ? 0xFFF0D6 : 0x233349))

    // ----- Left slot: legacy Heart Rate widgets or generic stat slot -----
    if (this.leftStat === 'hr') {
      this.w.heartIcon.setProperty(prop.MORE, {
        x: 112,
        y: 367,
        w: 21,
        h: 18,
        src: `font/hud_${hudPal}_heart.png`,
      })
      this.w.heartIcon.setProperty(prop.VISIBLE, true)
      const hrNum = this.statValues.hr
      const hrStr = typeof hrNum === 'number' && hrNum > 0 ? `${Math.round(hrNum)}` : '--'
      let hx = 140
      for (let i = 0; i < this.w.bpmDigits.length; i++) {
        const slot = this.w.bpmDigits[i]
        if (i >= hrStr.length) {
          slot.setProperty(prop.VISIBLE, false)
          continue
        }
        slot.setProperty(prop.MORE, {
          x: hx,
          y: 368,
          w: 15,
          h: 15,
          src: `font/sm_${hudPal}_${charToGlyphKey(hrStr[i])}.png`,
        })
        slot.setProperty(prop.VISIBLE, true)
        hx += 17
      }
      this.w.bpmLabel.setProperty(prop.MORE, {
        x: hx + 4,
        y: 368,
        w: 51,
        h: 15,
        src: `font/hud_${hudPal}_bpm.png`,
      })
      this.w.bpmLabel.setProperty(prop.VISIBLE, true)
      this.w.leftIcon.setProperty(prop.VISIBLE, false)
      this.w.leftLabel.setProperty(prop.VISIBLE, false)
      for (let i = 0; i < this.w.leftDigits.length; i++) {
        this.w.leftDigits[i].setProperty(prop.VISIBLE, false)
      }
    } else {
      this.w.heartIcon.setProperty(prop.VISIBLE, false)
      for (let i = 0; i < this.w.bpmDigits.length; i++) {
        this.w.bpmDigits[i].setProperty(prop.VISIBLE, false)
      }
      this.w.bpmLabel.setProperty(prop.VISIBLE, false)
      this._renderStatSlot('left', this.leftStat, hudPal)
    }

    // ----- Right slot: legacy Battery widgets or generic stat slot -----
    if (this.rightStat === 'battery') {
      this.w.batShell.setProperty(prop.MORE, {
        x: 256,
        y: 366,
        w: 33,
        h: 21,
        src: `font/hud_${hudPal}_battery.png`,
      })
      this.w.batShell.setProperty(prop.VISIBLE, true)
      const batNum = this.statValues.battery
      const hasBat = typeof batNum === 'number' && !isNaN(batNum)
      const pct = hasBat ? Math.max(0, Math.min(100, Math.round(batNum))) : 0
      const fillW = Math.max(1, Math.round((pct / 100) * 20))
      const batColor = pct <= 15 ? 0xE04038 : (pct <= 30 ? 0xF59E0B : fgHex)
      this.w.batFill.setProperty(prop.MORE, {
        x: 261,
        y: 371,
        w: fillW,
        h: 11,
        color: batColor,
      })
      this.w.batFill.setProperty(prop.VISIBLE, hasBat)

      const pctStr = hasBat ? `${pct}` : '--'
      let bx = 296
      for (let i = 0; i < this.w.batDigits.length; i++) {
        const slot = this.w.batDigits[i]
        if (i >= pctStr.length) {
          slot.setProperty(prop.VISIBLE, false)
          continue
        }
        slot.setProperty(prop.MORE, {
          x: bx,
          y: 368,
          w: 15,
          h: 15,
          src: `font/sm_${hudPal}_${charToGlyphKey(pctStr[i])}.png`,
        })
        slot.setProperty(prop.VISIBLE, true)
        bx += 17
      }
      this.w.batPct.setProperty(prop.MORE, {
        x: bx,
        y: 368,
        w: 15,
        h: 15,
        src: `font/sm_${hudPal}_pct.png`,
      })
      this.w.batPct.setProperty(prop.VISIBLE, hasBat)
      this.w.rightIcon.setProperty(prop.VISIBLE, false)
      this.w.rightLabel.setProperty(prop.VISIBLE, false)
      for (let i = 0; i < this.w.rightDigits.length; i++) {
        this.w.rightDigits[i].setProperty(prop.VISIBLE, false)
      }
    } else {
      this.w.batShell.setProperty(prop.VISIBLE, false)
      this.w.batFill.setProperty(prop.VISIBLE, false)
      for (let i = 0; i < this.w.batDigits.length; i++) {
        this.w.batDigits[i].setProperty(prop.VISIBLE, false)
      }
      this.w.batPct.setProperty(prop.VISIBLE, false)
      this._renderStatSlot('right', this.rightStat, hudPal)
    }
  },

  // -------------------------------------------------------------------------
  // Fetch Sequence (ball arc, bounce, dash, grab & trot home)
  // -------------------------------------------------------------------------
  _getFetchPose(now) {
    const targetX = this.fetchDir < 0 ? 72 : 184
    return getFetchAnimationPose(
      now - this.fetchStartTs,
      this.fetchDir,
      PIP_HOME_X,
      targetX,
    )
  },

  _updateSpeech(now, floatOffset) {
    const bubble = this.w.bubbleWoof
    if (!this.speechSlug || now >= this.speechUntil || !BUBBLES[this.speechSlug]) {
      this.speechSlug = null
      bubble.setProperty(prop.VISIBLE, false)
      return
    }
    const b = BUBBLES[this.speechSlug]
    const bx = Math.max(8, Math.min(SCREEN_W - b.w - 8, Math.round(this.pipX + 78 - b.w / 2)))
    bubble.setProperty(prop.MORE, {
      x: bx,
      y: 172 - floatOffset,
      w: b.w,
      h: b.h,
      src: b.src,
    })
    bubble.setProperty(prop.VISIBLE, true)
  },

  _updateFloatHearts(show) {
    const now = Date.now()
    for (let i = 0; i < this.w.floatHearts.length; i++) {
      const h = this.w.floatHearts[i]
      if (!show) {
        h.setProperty(prop.VISIBLE, false)
        continue
      }
      const phase = (((now - this.reactionStartTs) / 950) + i * 0.34) % 1
      const hx = this.pipX + 48 + i * 26 + Math.sin(phase * Math.PI * 2) * 5
      const hy = 254 - phase * 58
      h.setProperty(prop.MORE, {
        x: Math.round(hx),
        y: Math.round(hy),
      })
      h.setProperty(prop.VISIBLE, true)
    }
  },

  _renderBatteryOverlays(info, allow) {
    const visible = allow !== undefined ? allow
      : (!info.sleeping && !this.reactionMode && !this.hrExcited)
    const lowBat = visible && !this.isCharging && this.batteryValue < LOW_BATTERY_PCT
    this.w.lowBatIcon.setProperty(prop.VISIBLE, lowBat)
    const bolt = visible && this.isCharging
    if (bolt) {
      this.w.chargeBolt.setProperty(prop.Y, 184 - (this.tick % 3) * 3)
    }
    this.w.chargeBolt.setProperty(prop.VISIBLE, bolt)
  },

  _renderPip(optInfo) {
    const info = optInfo || this.cachedInfo || this._getTimeInfo()
    const isOutdoors = this._getActiveScene(info) !== 'office'
    const now = Date.now()
    if (this.reactionMode && now >= this.reactionUntil) {
      this.reactionMode = null
      this.pipX = PIP_HOME_X
      this.pipY = PIP_HOME_Y
    }

    // Strict priority: Sleep > User Actions > Step Celebration > High HR >
    // Low Battery / Charging > Morning Stretch > Micro Actions > Normal Idle
    let sprite = 'sprites/pip_idle_0.png'
    let showZzz = false
    let showDream = false
    let showHeartBubble = false
    let showFloatHearts = false
    let allowHat = true
    let allowOutfits = false
    let allowBatteryIcons = false
    let floatOffset = (this.tick % 5) * 2
    let showBall = false
    let ballX = 212
    let ballY = 245
    let ballSquash = false
    let showButterfly = false
    let butterflyX = -24
    let butterflyY = 200
    let normalIdle = false

    this.pipX = PIP_HOME_X
    this.pipY = PIP_HOME_Y

    if (info.sleeping) {
      sprite = `sprites/pip_sleep_${Math.floor(this.tick / 3) % 2}.png`
      allowHat = false
      const dreamPhase = (Math.floor(this.tick / 12) % 3) === 2
      showZzz = !dreamPhase
      showDream = dreamPhase
    } else if (this.reactionMode === 'poke') {
      sprite = `sprites/pip_poke_${(this.tick - this.reactionStartTick) % 4}.png`
      floatOffset = (this.tick % 4) * 4
    } else if (this.reactionMode === 'feed') {
      sprite = `sprites/pip_eat_${(this.tick - this.reactionStartTick) % EAT_FRAMES}.png`
      showHeartBubble = true
      floatOffset = (this.tick % 6) * 2
    } else if (this.reactionMode === 'fetch') {
      const pose = this._getFetchPose(now)
      sprite = pose.sprite
      this.pipX = pose.pipX
      showBall = pose.ballVisible
      ballX = pose.ballX
      ballY = pose.ballY
      ballSquash = pose.ballSquash
      allowHat = false
    } else if (this.reactionMode === 'belly') {
      sprite = `sprites/pip_belly_${(this.tick - this.reactionStartTick) % 4}.png`
      showFloatHearts = true
      allowHat = false
    } else if (this.reactionMode === 'trick') {
      sprite = `sprites/pip_trick_${(this.tick - this.reactionStartTick) % 4}.png`
    } else if (this.reactionMode === 'playdead') {
      const f = Math.floor(((now - this.reactionStartTick) / 1000) % 4)
      sprite = `sprites/pip_playdead_${f}.png`
      allowHat = false
    } else if (this.reactionMode === 'celebrate') {
      sprite = `sprites/pip_celebrate_${this.tick % 4}.png`
      showFloatHearts = true
    } else if (this.hrExcited) {
      sprite = `sprites/pip_excited_${this.tick % 3}.png`
    } else if (this.isCharging) {
      sprite = `sprites/pip_charge_${Math.floor(this.tick / 2) % 3}.png`
      allowBatteryIcons = true
      allowOutfits = true
    } else if (this.batteryValue < LOW_BATTERY_PCT) {
      sprite = `sprites/pip_droopy_${Math.floor(this.tick / 3) % 2}.png`
      allowBatteryIcons = true
      allowOutfits = true
    } else if (this.reactionMode === 'stretch') {
      const f = Math.min(2, Math.floor((now - this.reactionStartTick) / 900))
      sprite = `sprites/pip_stretch_${f}.png`
    } else if (this.microMode) {
      const microElapsed = now - this.microStartTs
      if (this.microMode === 'butterfly') {
        const p = Math.min(1, microElapsed / 5200)
        butterflyX = -24 + p * 500
        butterflyY = 214 + Math.sin(p * Math.PI * 3) * 28
        showButterfly = true
        allowOutfits = true
        if (p > 0.78) sprite = 'sprites/pip_micro_hop.png'
        else sprite = butterflyX < this.pipX + 63 ? 'sprites/pip_look_left.png' : 'sprites/pip_look_right.png'
      } else if (this.microMode === 'tilt') {
        sprite = 'sprites/pip_micro_tilt.png'
      } else if (this.microMode === 'scratch') {
        sprite = `sprites/pip_micro_scratch_${Math.floor(microElapsed / 500) % 2}.png`
      } else {
        sprite = `sprites/pip_micro_sneeze_${Math.min(2, Math.floor(microElapsed / 360))}.png`
      }
    } else {
      // Normal idle 4-frame cycle (occasional cute blink on frame 3!)
      normalIdle = true
      const cycle = this.tick % 10
      const idleIdx = cycle === 9 ? 3 : (this.tick % 3)
      sprite = `sprites/pip_idle_${idleIdx}.png`
      if (this.weatherKind === 'cold') this.pipY = PIP_HOME_Y + (this.tick % 2)
      allowOutfits = true
      allowBatteryIcons = true
    }

    const seasonalIdleSprite = normalIdle && holidayIdleSprite(info.holidays, this.tick)
    if (seasonalIdleSprite) sprite = seasonalIdleSprite

    this.w.pip.setProperty(prop.MORE, {
      x: this.pipX,
      y: this.pipY,
      src: sprite,
    })

    // Fetch tennis ball (hides once clamped in Pip's mouth)
    if (showBall) {
      this.w.ball.setProperty(prop.MORE, {
        x: ballX - (ballSquash ? 7 : 8),
        y: ballY - (ballSquash ? 6 : 7),
        w: ballSquash ? 14 : 16,
        h: ballSquash ? 12 : 14,
        src: ballSquash ? 'sprites/tennis_ball_squash.png' : 'sprites/tennis_ball.png',
      })
    }
    this.w.ball.setProperty(prop.VISIBLE, showBall)

    // Butterfly chase
    if (showButterfly) {
      this.w.butterfly.setProperty(prop.MORE, {
        x: Math.round(butterflyX),
        y: Math.round(butterflyY),
        src: `sprites/butterfly_${this.tick % 2}.png`,
      })
    }
    this.w.butterfly.setProperty(prop.VISIBLE, showButterfly)

    // Weather outfits (aligned to Pip's 3x pixel grid at home position)
    this.w.outfitSunglasses.setProperty(prop.VISIBLE, isOutdoors && allowOutfits && this.weatherKind === 'sunny')
    this.w.outfitUmbrella.setProperty(prop.VISIBLE, isOutdoors && allowOutfits && this.weatherKind === 'rain')
    this.w.outfitScarf.setProperty(prop.VISIBLE, isOutdoors && allowOutfits && this.weatherKind === 'cold')
    this._renderBatteryOverlays(info, allowBatteryIcons)

    // Floating Zzz rising upward
    this.w.zzz.setProperty(prop.VISIBLE, showZzz)
    if (showZzz) {
      const zy = 246 - (this.tick % 6) * 4
      this.w.zzz.setProperty(prop.MORE, {
        y: zy,
        src: `sprites/zzz_${this.tick % 2}.png`,
      })
    }

    // Dreaming thought bubble cycling bone / tiny sheep
    this.w.dreamBubble.setProperty(prop.VISIBLE, showDream)
    if (showDream) {
      const dreamType = (Math.floor(this.tick / 6) % 2 === 0) ? 'bone' : 'sheep'
      this.w.dreamBubble.setProperty(prop.MORE, {
        y: 218 - (this.tick % 3) * 2,
        src: `sprites/dream_${dreamType}.png`,
      })
    }

    // Contextual mood speech bubble & floating pixel hearts
    this._updateSpeech(now, floatOffset)
    this.w.bubbleHeart.setProperty(prop.VISIBLE, showHeartBubble)
    if (showHeartBubble) {
      this.w.bubbleHeart.setProperty(prop.Y, 176 - floatOffset)
    }
    this._updateFloatHearts(showFloatHearts)

    // Holiday hats
    const integratedHat = normalIdle && (
      info.holidays.isChristmas || info.holidays.isBirthday || info.holidays.isHalloween
    )
    const hatsOn = allowHat && this.pipX === PIP_HOME_X && !integratedHat
    this.w.hatSanta.setProperty(prop.VISIBLE, hatsOn && info.holidays.isChristmas)
    this.w.hatParty.setProperty(prop.VISIBLE, hatsOn && !info.holidays.isChristmas && info.holidays.isBirthday)
    this.w.hatWitch.setProperty(
      prop.VISIBLE,
      hatsOn && !info.holidays.isChristmas && !info.holidays.isBirthday && info.holidays.isHalloween,
    )

    // Hide treat bone while sleeping
    this.w.treatBone.setProperty(prop.VISIBLE, !info.sleeping)
  },
})
