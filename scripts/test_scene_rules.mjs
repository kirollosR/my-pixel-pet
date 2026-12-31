import assert from 'node:assert/strict'
import test from 'node:test'
import { getFetchAnimationPose } from '../watchface/fetch_animation.mjs'
import { calendarHolidayFlags, isBeachCity, isOfficeHours, moonPhaseIndex } from '../watchface/scene_rules.mjs'

test('office is shown Monday to Friday from 10:00 through 17:59', () => {
  assert.equal(isOfficeHours({ weekday: 1, hour: 10, minute: 0 }, true), true)
  assert.equal(isOfficeHours({ weekday: 5, hour: 17, minute: 59 }, true), true)
  assert.equal(isOfficeHours({ weekday: 1, hour: 9, minute: 59 }, true), false)
  assert.equal(isOfficeHours({ weekday: 5, hour: 18, minute: 0 }, true), false)
})

test('weekends, vacation mode, and invalid weekdays never show the office', () => {
  assert.equal(isOfficeHours({ weekday: 6, hour: 12, minute: 0 }, true), false)
  assert.equal(isOfficeHours({ weekday: 7, hour: 12, minute: 0 }, true), false)
  assert.equal(isOfficeHours({ weekday: 2, hour: 12, minute: 0 }, false), false)
  assert.equal(isOfficeHours({ weekday: 0, hour: 12, minute: 0 }, true), false)
})

test('coastal city detection is case-insensitive and tolerates missing weather data', () => {
  assert.equal(isBeachCity('  Alexandria  '), true)
  assert.equal(isBeachCity('Marsa Alam'), true)
  assert.equal(isBeachCity('North Coast, Egypt'), true)
  assert.equal(isBeachCity('Cairo'), false)
  assert.equal(isBeachCity(''), false)
  assert.equal(isBeachCity(null), false)
})

test('moon phase and seasonal holiday dates are calculated correctly', () => {
  assert.equal(moonPhaseIndex(2000, 1, 6), 0)
  assert.equal(moonPhaseIndex(2000, 1, 21), 8)
  assert.ok(moonPhaseIndex(2026, 12, 31) >= 0)
  assert.ok(moonPhaseIndex(2026, 12, 31) < 16)
  assert.equal(calendarHolidayFlags(2026, 12, 31).isNewYear, true)
  assert.equal(calendarHolidayFlags(2027, 1, 1).isNewYear, true)
  assert.equal(calendarHolidayFlags(2026, 2, 14).isValentines, true)
  assert.equal(calendarHolidayFlags(2026, 3, 21).isMothersDay, true)
  assert.equal(calendarHolidayFlags(2026, 4, 13).isShamElNessim, true)
  assert.equal(calendarHolidayFlags(2026, 4, 12).isEaster, true)
  assert.equal(calendarHolidayFlags(2026, 10, 31).isHalloween, true)
  assert.equal(calendarHolidayFlags(2026, 10, 6).isEgyptNationalDay, true)
})

test('fetch motion remains continuous and carries the ball home in either direction', () => {
  const leftPose = (elapsed) => getFetchAnimationPose(elapsed, -1, 138, 72)
  const rightPose = (elapsed) => getFetchAnimationPose(elapsed, 1, 138, 184)

  assert.equal(leftPose(0).pipX, 138)
  assert.ok(leftPose(1250).pipX < 138 && leftPose(1250).pipX > 72)
  assert.ok(rightPose(1250).pipX > 138 && rightPose(1250).pipX < 184)

  const catchPose = leftPose(2150)
  assert.equal(catchPose.ballVisible, true)
  assert.ok(catchPose.ballY > 254 && catchPose.ballY < 294)

  const returning = leftPose(3300)
  assert.equal(returning.ballVisible, true)
  assert.equal(returning.ballX, returning.pipX + 63)
  assert.equal(returning.ballY, 254)

  for (const boundary of [700, 1800, 2500, 4100]) {
    const before = leftPose(boundary - 1)
    const after = leftPose(boundary)
    assert.ok(Math.abs(before.pipX - after.pipX) <= 1)
    assert.ok(Math.abs(before.ballX - after.ballX) <= 1)
    assert.ok(Math.abs(before.ballY - after.ballY) <= 2)
  }
})
