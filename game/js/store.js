// Settings and best laps, kept in this browser only.
const KEY = 'ioniq5n-knockhill-';
export const DEFAULTS = {units: 'mph', sky: 'sunny', quality: 'high', adapt: true, volume: .7, motor: 1, engine: 'ignition', blur: true, fov: 62, hud: 'full', fps: false, view: 'driver', mouse: 'look', mouseSens: 1, steerSens: 1, keySpeed: 1, keyFoot: true, dead: .10, rumble: true, wheel: null, gears: 'none', coast: 1, pitLimiter: true, preset: 'normal', assists: null, colour: 'ecotronic', ghost: true, damage: true, smoke: 1,
  practice: {start: 'line', way: 'full'}, trackday: {cars: 7, who: null, start: 'line', way: 'full'}, race: {way: 'full', laps: 5, count: 9, who: null, level: 97, even: true, grid: 'back'}, roam: {start: 'gate', cars: 4}, kart: {type: 'race', laps: 8, count: 7, level: 96, grid: 'back'}};
const read = (k, d) => { try { const v = localStorage.getItem(KEY + k); return v ? JSON.parse(v) : d; } catch { return d; } }, write = (k, v) => { try { localStorage.setItem(KEY + k, JSON.stringify(v)); return true; } catch { return false; } };
export const settings = (() => { const s = read('settings', {}), o = {...DEFAULTS, ...s}; for (const k of ['practice', 'trackday', 'race', 'roam', 'kart']) o[k] = {...DEFAULTS[k], ...(s[k] || {})}; return o; })();
export const save = () => write('settings', settings);
// each layout keeps its own laps: full, reverse, kart
export const laps = {id: 'full', tail: '', list: read('laps', []), best: read('best', null), sectors: read('sectors', [null, null, null]),
  on(id) { if (this.id === id) return; this.id = id; const t = this.tail = id === 'full' ? '' : '-' + id; this.list = read('laps' + t, []); this.best = read('best' + t, null); this.sectors = read('sectors' + t, [null, null, null]); }, bestOf(id) { return id === this.id ? this.best : read('best' + (id === 'full' ? '' : '-' + id), null); },
  add(r) { this.list.push(r); this.list.sort((a, b) => a.time - b.time); this.list.length = Math.min(this.list.length, 25); write('laps' + this.tail, this.list); },
  setBest(b) { this.best = b; write('best' + this.tail, b); }, setSectors(s) { this.sectors = s; write('sectors' + this.tail, s); }, clear() { this.list = []; this.best = null; this.sectors = [null, null, null]; for (const k of ['laps', 'best', 'sectors']) try { localStorage.removeItem(KEY + k + this.tail); } catch {} }};
export const time = (t, sign) => { if (t === null || t === undefined || !isFinite(t)) return '–'; const a = Math.abs(t), ms = Math.round(a * 1000), m = Math.floor(ms / 60000), s = Math.floor(ms / 1000) % 60, r = String(ms % 1000).padStart(3, '0'); return (sign ? (t < 0 ? '−' : '+') : '') + (m || !sign ? m + ':' + String(s).padStart(2, '0') : s) + '.' + r; };
export const secs = t => t === null || t === undefined ? '–' : t.toFixed(3);
