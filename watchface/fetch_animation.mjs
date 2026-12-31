const MOUTH_OFFSET_X = 63

export function getFetchAnimationPose(elapsedMs, direction, homeX, targetX) {
  const elapsed = Math.max(0, elapsedMs)
  const dir = direction < 0 ? -1 : 1
  const homeMouthX = homeX + MOUTH_OFFSET_X
  const targetBallX = targetX + MOUTH_OFFSET_X
  let frame = 0
  let pipX = homeX
  let ballVisible = false
  let ballX = homeMouthX
  let ballY = 254
  let ballSquash = false

  if (elapsed < 700) {
    const t = elapsed / 700
    ballVisible = true
    ballX = homeMouthX + (targetBallX - homeMouthX) * t
    ballY = 254 + 40 * t - Math.sin(t * Math.PI) * 52
  } else if (elapsed < 1800) {
    const t = (elapsed - 700) / 1100
    frame = t < 0.55 ? 1 : 2
    const eased = t * t * (3 - 2 * t)
    pipX = homeX + (targetX - homeX) * eased
    ballVisible = true
    const bounce = Math.abs(Math.sin(t * Math.PI * 2))
    ballX = targetBallX + dir * Math.sin(t * Math.PI * 2) * 16
    ballY = 294 - bounce * 24
    ballSquash = bounce < 0.14
  } else if (elapsed < 2500) {
    frame = 3
    pipX = targetX
    const t = (elapsed - 1800) / 700
    const eased = t * t * (3 - 2 * t)
    ballVisible = true
    ballX = targetBallX
    ballY = 294 - 40 * eased
  } else if (elapsed < 4100) {
    const t = (elapsed - 2500) / 1600
    frame = 4
    const eased = t * t * (3 - 2 * t)
    pipX = targetX + (homeX - targetX) * eased
    ballVisible = true
    ballX = pipX + MOUTH_OFFSET_X
    ballY = 254
  } else {
    frame = 5
    ballVisible = true
    ballX = homeMouthX
    ballY = 254
  }

  return {
    sprite: `sprites/pip_fetch_${frame}.png`,
    pipX: Math.round(pipX),
    ballVisible,
    ballX: Math.round(ballX),
    ballY: Math.round(ballY),
    ballSquash,
  }
}
