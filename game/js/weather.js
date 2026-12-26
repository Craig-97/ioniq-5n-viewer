// The weather: what falls, what lies on the ground, how much grip that leaves, and how much light comes through.
const clamp = (x, a, b) => x < a ? a : x > b ? b : x, mix = (a, b, t) => a + (b - a) * t;
export const KINDS = [['sunny', 'Sunny'], ['overcast', 'Overcast'], ['rain', 'Rain'], ['snow', 'Snow'], ['dynamic', 'Changing']];
// cloud 0..1; rain and flakes: how hard they fall
const SKY = {sunny: {cloud: 0, rain: 0, flakes: 0}, overcast: {cloud: .88, rain: 0, flakes: 0}, shower: {cloud: .94, rain: .45, flakes: 0}, rain: {cloud: 1, rain: .85, flakes: 0}, snow: {cloud: 1, rain: 0, flakes: .8}};
// Share of the dry grip on each kind of ground (asphalt, kerb, paint, grass, gravel, hard standing, none), wet through and under trodden snow.
// Wet asphalt: chosen so that a lap in the rain takes about 11 % longer, as BTCC cars do at Knockhill (about 57 s against 51 s). Paint, kerbs and grass suffer more. Snow: road tyres made for summer; estimates.
const WET = [.77, .56, .56, .62, .95, .74, 1, .80, .90, .82, 1], SNOW = [.30, .28, .28, .55, .75, .30, 1, .40, .62, .75, 1], SLICK = .84;   // SLICK: karts run treadless tyres
export class Weather {
  constructor(kind = 'sunny', rnd = Math.random) {
    this.kind = kind; this.rnd = rnd; const s = SKY[kind] || SKY[['sunny', 'overcast', 'overcast', 'shower'][Math.floor(rnd() * 4)]]; Object.assign(this, {cloud: s.cloud, rain: s.rain, flakes: s.flakes, wet: s.rain ? clamp(.45 + s.rain * .6, 0, 1) : 0, pool: s.rain ? s.rain * .9 : 0, snow: s.flakes ? 1 : 0, time: 0, to: s, left: 50 + rnd() * 70, news: null, was: s});
  }
  get dry() { return this.wet < .02 && this.snow < .02; }
  step(dt) {
    this.time += dt; if (this.kind !== 'dynamic') { if (this.kind === 'rain') this.rain = clamp(.78 + .16 * Math.sin(this.time * .05) + .06 * Math.sin(this.time * .17), 0, 1); return; }
    // changing: the sky takes half a minute or so to turn, and never goes from bright sun straight to a downpour
    if ((this.left -= dt) < 0) { const k = Object.keys(SKY).find(k => SKY[k] === this.to), next = {sunny: ['overcast'], overcast: ['sunny', 'shower', 'rain'], shower: ['overcast', 'rain'], rain: ['shower', 'shower', 'overcast']}[k], n = next[Math.floor(this.rnd() * next.length)]; if (SKY[n].rain && !this.to.rain) this.news = 'rain'; else if (!SKY[n].rain && this.to.rain) this.news = 'dry'; this.to = SKY[n]; this.left = 55 + this.rnd() * 95; }
    const go = (k, t) => { this[k] += (this.to[k] - this[k]) * (1 - Math.exp(-dt / t)); if (Math.abs(this[k] - this.to[k]) < .003) this[k] = this.to[k]; }; go('cloud', 14); if (!this.to.rain || this.cloud > .75) go('rain', 9);
    // rain wets the road within a minute; it dries over several, faster in the sun; standing water goes first
    const dry = this.rain < .04; this.wet = clamp(this.wet + (dry ? -dt / mix(330, 170, 1 - this.cloud) : this.rain * dt / 32), 0, dry ? 1 : Math.max(this.wet, clamp(.45 + this.rain * .6, 0, 1))); this.pool += ((dry ? 0 : this.rain * .9) - this.pool) * (1 - Math.exp(-dt / (dry ? 40 : 55)));
  }
  // how wet it is where the cars run: their tyres clear the line first
  line(on = 1) { return clamp(this.wet * 1.25 - on * (1 - this.rain) * (1 - this.wet) * .9, 0, 1); }
  // share of the dry grip: kind of ground, whether on the driven line (0..1), slick tyres, speed (m/s): standing water lifts the tyres at speed
  grip(kind, on = 1, slick = false, v = 0) { let g = 1; if (this.wet > 0) { const w = kind === 0 ? this.line(on) : this.wet; g *= 1 - (1 - (WET[kind] ?? 1) * (slick ? SLICK : 1)) * w ** .7; if (kind === 0 && this.pool > .2 && v > 26) g *= 1 - Math.min(.14, (v - 26) * .007 * this.pool); } if (this.snow > 0) g *= 1 - (1 - (SNOW[kind] ?? 1) * mix(.92, 1.12, on)) * this.snow; return g; }
  // the pictures: share of direct sun, brightness of the sky, thickness of the haze, camera gain
  light() { const c = this.cloud, h = Math.max(this.rain, this.flakes); return {sun: (1 - c) ** 1.6, cloud: c, sky: [mix(1, 1.52, c), mix(1, 1.30, c), mix(1, 1.02, c)].map(v => v * (1 - .22 * this.rain)), haze: 1 + c * 1.2 + this.rain * 9 + this.flakes * 13, gain: 1 + c * .22 + this.rain * .10}; }
}
