const BEACH_PLACES = [
  'hurghada', 'ghardaqa', 'gouna', 'sahl hasheesh', 'makadi', 'soma bay', 'safaga',
  'quseir', 'qusair', 'marsa alam', 'sokhna', 'suez', 'zafarana', 'ras sudr', 'sharm',
  'dahab', 'nuweiba', 'taba', 'alexandria', 'alamein', 'sahel', 'north coast',
  'marsa matrouh', 'matruh', 'matrouh', 'ras el hekma', 'sidi abdel rahman',
  'port said', 'ras el bar', 'beach',
]

const DAY_MS = 86400000
const LUNAR_MONTH_DAYS = 29.530588853
const KNOWN_NEW_MOON_UTC = Date.UTC(2000, 0, 6, 18, 14)

function westernEasterDay(year) {
  const a = year % 19
  const b = Math.floor(year / 100)
  const c = year % 100
  const d = Math.floor(b / 4)
  const e = b % 4
  const f = Math.floor((b + 8) / 25)
  const g = Math.floor((b - f + 1) / 3)
  const h = (19 * a + b - d - g + 15) % 30
  const i = Math.floor(c / 4)
  const k = c % 4
  const l = (32 + 2 * e + 2 * i - h - k) % 7
  const m = Math.floor((a + 11 * h + 22 * l) / 451)
  const month = Math.floor((h + l - 7 * m + 114) / 31)
  const day = ((h + l - 7 * m + 114) % 31) + 1
  return Date.UTC(year, month - 1, day) / DAY_MS
}

function orthodoxEasterDay(year) {
  const a = year % 4
  const b = year % 7
  const c = year % 19
  const d = (19 * c + 15) % 30
  const e = (2 * a + 4 * b - d + 34) % 7
  const month = Math.floor((d + e + 114) / 31)
  const day = ((d + e + 114) % 31) + 1
  return Date.UTC(year, month - 1, day + 13) / DAY_MS
}

export function isOfficeHours(info, enabled) {
  if (!enabled || !info || !Number.isInteger(info.weekday) ||
      !Number.isInteger(info.hour) || !Number.isInteger(info.minute)) {
    return false
  }
  if (info.weekday < 1 || info.weekday > 5) return false
  const minutes = info.hour * 60 + info.minute
  return minutes >= 10 * 60 && minutes < 18 * 60
}

export function isBeachCity(cityName) {
  const city = typeof cityName === 'string' ? cityName.toLowerCase().trim() : ''
  return !!city && BEACH_PLACES.some((place) => city.includes(place))
}

export function moonPhaseIndex(year, month, day) {
  const dateMs = Date.UTC(year, month - 1, day, 12)
  const age = (((dateMs - KNOWN_NEW_MOON_UTC) / DAY_MS) % LUNAR_MONTH_DAYS + LUNAR_MONTH_DAYS) % LUNAR_MONTH_DAYS
  return Math.round((age / LUNAR_MONTH_DAYS) * 16) % 16
}

export function calendarHolidayFlags(year, month, day) {
  const today = Date.UTC(year, month - 1, day) / DAY_MS
  const westernEaster = westernEasterDay(year)
  const orthodoxEaster = orthodoxEasterDay(year)
  const dateKey = `${month}-${day}`

  return {
    isNewYear: (month === 12 && day === 31) || (month === 1 && day === 1),
    isValentines: month === 2 && day === 14,
    isMothersDay: month === 3 && day === 21,
    isEaster: (today >= westernEaster - 2 && today <= westernEaster + 1) || today === orthodoxEaster,
    isShamElNessim: today === orthodoxEaster + 1,
    isHalloween: month === 10 && day === 31,
    isEgyptNationalDay: ['1-25', '4-25', '6-30', '7-23', '10-6'].includes(dateKey),
  }
}
