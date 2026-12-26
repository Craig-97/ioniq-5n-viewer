// the rally stage: the school's Fiesta driven round it both ways by the computer driver: node game/test/rally.mjs
import fs from 'fs'; import {Car, ASSISTS} from '../js/physics.js'; import {Line, Driver} from '../js/driver.js'; import {Lap} from '../js/ground.js'; import {rallySpec} from '../js/rally.js'; import {full} from '../js/roster.js'; import {ground, assets} from './setup.mjs';
const roam = JSON.parse(fs.readFileSync(assets + 'roam.json')), off = JSON.parse(fs.readFileSync(assets + 'lines.json')), cars = JSON.parse(fs.readFileSync(assets + 'cars/cars.json')), spec = rallySpec(full(cars.find(c => c.id === 'fiestazetecs'))), DT = 1 / 480;
let bad = 0; for (const back of [false, true]) for (const pace of [1, .95, .9]) {
  const lap = Lap.rally(roam.rally, off[back ? 'rallyback' : 'rally'], back), line = new Line(lap), c = new Car(spec, ground, {...ASSISTS.off, abs: 0}), p = lap.point(2.4, 0), d = new Driver(c, line, {pace}); c.place(p.x, p.z, p.tx, p.tz, 0); let t = 0, last = 0, out = 0, worst = 0, top = 0, done = 0, at = 0;
  while (t < 200 && !done) { c.step(DT, d.update(DT)); t += DT; const s = d.f.s; if (last > lap.length - 50 && s < 40) done = t; last = s; top = Math.max(top, c.speed); if (Math.abs(d.f.lat) > lap.get(s, 7) + 1.6) out += DT; if (Math.abs(d.latErr) > worst) { worst = Math.abs(d.latErr); at = s; } }
  if (pace <= .9 && (!done || out > .5)) bad++; console.log(back ? 'reverse  ' : 'clockwise', 'pace', pace, done ? done.toFixed(1) + ' s' : 'DID NOT FINISH at ' + last.toFixed(0), 'top', (top * 2.237).toFixed(0), 'mph, off', out.toFixed(1), 's, furthest from line', worst.toFixed(2), 'at', at.toFixed(0));
}
process.exit(bad ? 1 : 0);
