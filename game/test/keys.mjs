// A clumsy driver on the keyboard: keys fully on or off, a late reaction, never two changes within 70 ms. Says whether the game can be driven that way.
//   node test/keys.mjs [pace, 1 = the best line speed] [reaction in s]
const none = () => 0; Object.assign(globalThis, {addEventListener: none, document: {addEventListener: none, pointerLockElement: null}}); Object.defineProperty(globalThis, 'navigator', {value: {getGamepads: () => []}, configurable: true});
const {Input} = await import('../js/input.js'), {Car, IONIQ, ASSISTS} = await import('../js/physics.js'), {Line, Driver, trackGrip} = await import('../js/driver.js'), {ground, lap} = await import('./setup.mjs'); const line = new Line(lap);
const pace = +(process.argv[2] || .92), late = +(process.argv[3] || .18), set = {mouse: 'look', steerSens: 1, keySpeed: 1, dead: .1}; let bad = 0;
for (const name of ['easy', 'normal', 'off']) {
  const c = new Car(IONIQ, ground, ASSISTS[name]), p = lap.point(1800, lap.get(1800, 4)), d = new Driver(c, line, {pace}), I = new Input({addEventListener: none}, set), at = {}; I.start(); c.place(p.x, p.z, p.tx, p.tz, 30); c.boostWanted = 0; let t = 0, last = 1800, t0 = null, off = 0, spins = 0, spun = false, wide = 0, laps = [], presses = 0;
  const key = (k, on) => { if (!!I.down[k] === on || t - (at[k] ?? -1) < .07) return; I.down[k] = on; at[k] = t; if (on) presses++; };
  while (laps.length < 3 && t < 330) {
    // where the car will be when the hands move, and the line a little further on: people look ahead
    d.update(1 / 60); const s0 = d.f.s, v = Math.max(4, c.speed), hd = c.heading, r = (hd - (at.h ?? hd) + 9.42477796) % 6.28318531 - 3.14159265; at.h = hd; at.r = (at.r || 0) * .8 + r * 60 * .2; const h1 = hd + at.r * late, px = c.p[0] + c.v[0] * late, pz = c.p[2] + c.v[2] * late, L = 5 + v * .48, g = (s0 + v * late + L) % lap.length, P = lap.point(g, line.lane(0, g)), dx = P.x - px, dz = P.z - pz, y = dx * Math.cos(h1) - dz * Math.sin(h1), k = 2 * y / (dx * dx + dz * dz), S = IONIQ;
    const s = Math.max(-1, Math.min(1, k * (S.wheelbase + .0032 * v * v) / S.steerMax)), aim = u => line.get(d.sp.v, (s0 + v * (late + u)) % lap.length) * pace, br = v > aim(.12) + .8 ? 1 : v > aim(.12) + .2 && I.down.brake ? .2 : 0, th = v < aim(.25) - .4 ? 1 : v < aim(.25) + .2 ? .3 : 0, e = s - I.steer * .75; key('left', s > .02 && e > 0); key('right', s < -.02 && e < 0); key('throttle', th > (I.down.throttle ? .25 : .5)); key('brake', br > (I.down.brake ? .15 : .35));
    const o = I.read(1 / 60, c); c.track = trackGrip(d.f.s); for (let i = 0; i < 8; i++) c.step(1 / 480, o); t += 1 / 60; const out = c.wheels.every(q => q.kind > 2); if (out) off += 1 / 60; const beta = Math.abs(Math.atan2(c.v[0] * c.R[0] + c.v[2] * c.R[6], c.forward)); if (beta > 1.2 && c.speed > 4) { if (!spun) spins++; spun = true; } else if (beta < .3) spun = false; wide = Math.max(wide, Math.abs(d.latErr));
    const q = d.f.s; if (last > 1900 && q < 100) { if (t0 !== null) laps.push(+(t - t0).toFixed(1)); t0 = t; } last = q;
  }
  console.log(name.padEnd(7), 'laps', laps.join(' ') || 'none', '| off the track', off.toFixed(1), 's | spins', spins, '| furthest from the line', wide.toFixed(1), 'm | key presses a second', (presses / t).toFixed(1)); if (name !== 'off' && (laps.length < 3 || spins)) bad++;
}
process.exit(bad ? 1 : 0);
