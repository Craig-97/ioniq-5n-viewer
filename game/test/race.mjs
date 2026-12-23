// Races and a track day without graphics: node game/test/race.mjs
import fs from 'fs'; import {World} from '../js/world.js'; import {IONIQ, carFrom, ASSISTS} from '../js/physics.js'; import {ground, lap, buf} from './setup.mjs';
const barriers = JSON.parse(fs.readFileSync(new URL('../barriers.json', import.meta.url))); void buf;
const golf = carFrom({id: 'g', name: 'Golf GTI', length: 4.268, width: 1.79, height: 1.482, wheelbase: 2.62, trackF: 1.53, trackR: 1.51, radiusF: .32, mass: 1390, powerKW: 180, torqueNm: 370, drive: 'fwd', frontWeight: .62, cdA: .69, topSpeedMph: 155, redline: 6800, idle: 800, gears: [2.92, 1.79, 1.14, .78, .8, .64].sort((a, b) => b - a), finalDrive: 4.77, mu: 1.18});
for (const mode of ['race', 'trackday', 'practice']) {
  const n = mode === 'practice' ? 0 : 11, w = new World({ground, lap, barriers}, {mode, laps: 3, seed: 5, assists: ASSISTS.real, field: Array.from({length: n}, (_, i) => ({spec: mode === 'trackday' && i % 2 ? golf : IONIQ, pace: 1 - i * .008}))}); w.auto = true; let hits = 0, big = 0, wall = 0, t0 = performance.now(), T = mode === 'practice' ? 130 : 215, out = 0;
  for (let i = 0; i < T * 60; i++) { w.step(1 / 60, {steer: 0, throttle: 0, brake: 0}); for (const e of w.cars) { if (e.car.hit > .3) { hits++; big = Math.max(big, e.car.hit); if (process.argv[2]) console.log(w.time.toFixed(1), e.i, 'hit', e.car.hit.toFixed(1), 's', e.f.s.toFixed(0), 'lat', e.f.lat.toFixed(1)); } e.car.hit = 0; if (e.out) out += 1 / 60; } }
  console.log(mode, 'ms per picture', ((performance.now() - t0) / T / 60).toFixed(2), 'contacts', hits, 'hardest m/s', big.toFixed(1), 'car seconds off the road', out.toFixed(1)); for (const e of (w.rank || w.cars)) console.log(' ', e.i, e.spec.id, 'grid', e.grid, 'pace', e.pace.toFixed(3), 'laps', e.timer.laps.map(l => l.time.toFixed(2) + (l.valid ? '' : '*')).join(' '), 'sectors', (e.timer.last?.split || []).map(x => x.toFixed(2)).join(' '), e.done ? 'finished ' + e.total.toFixed(2) : '');
}

