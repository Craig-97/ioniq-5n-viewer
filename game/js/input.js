// Keyboard, mouse, controller and steering wheel, all turned into the same few numbers for the car.
const clamp = (x, a, b) => x < a ? a : x > b ? b : x;
export const KEYS = {left: ['ArrowLeft', 'KeyA'], right: ['ArrowRight', 'KeyD'], throttle: ['ArrowUp', 'KeyW'], brake: ['ArrowDown', 'KeyS'], handbrake: ['Space'], boost: ['ShiftLeft', 'ShiftRight', 'KeyN'], up: ['KeyE'], down: ['KeyQ'], camera: ['KeyC'], back: ['KeyB'], reset: ['KeyR'], pause: ['Escape', 'KeyP'], map: ['KeyM'], hud: ['KeyH'], ghost: ['KeyG'], mute: ['KeyU'], eshift: ['KeyX'], sound: ['KeyZ'], esc: ['KeyO'], act: ['KeyF']};
const BY = {}; for (const k in KEYS) for (const c of KEYS[k]) BY[c] = k;
// standard layout of a controller
const PAD = {handbrake: 0, boost: 2, back: 1, camera: 3, down: 4, up: 5, pause: 9, reset: 8, esc: 13, hud: 12, eshift: 14, sound: 15, act: 11};
export class Input {
  constructor(el, set) {
    this.el = el; this.set = set; this.down = {}; this.tapped = {}; this.steer = 0; this.thr = 0; this.brk = 0; this.device = 'keyboard'; this.mouse = {x: 0, l: false, r: false, dx: 0, dy: 0, drag: false}; this.look = {x: 0, y: 0}; this.padWas = []; this.on = false; this.tap = () => 0; this.menu = () => 0; this.repeat = 0; this.rumbleT = 0;
    addEventListener('keydown', e => { const typing = /INPUT|SELECT|TEXTAREA/.test(e.target.tagName) && e.target.type !== 'range' && e.target.type !== 'checkbox'; if (typing || e.ctrlKey || e.metaKey || e.altKey) return; const k = BY[e.code]; if (!this.on) { if (!e.repeat || /Arrow/.test(e.code)) this.menu({ArrowUp: 'up', ArrowDown: 'down', ArrowLeft: 'left', ArrowRight: 'right', Escape: 'back'}[e.code], e); return; } if (!k) return; e.preventDefault(); this.device = this.set.mouse === 'drive' && this.locked ? 'mouse' : 'keyboard'; if (!e.repeat) { this.down[k] = true; this.tap(k); } });
    addEventListener('keyup', e => { const k = BY[e.code]; if (k) this.down[k] = KEYS[k].some(c => c !== e.code && this.held?.has(c)); });
    this.held = new Set(); addEventListener('keydown', e => this.held.add(e.code), true); addEventListener('keyup', e => this.held.delete(e.code), true); addEventListener('blur', () => { this.held.clear(); this.down = {}; this.mouse.l = this.mouse.r = false; });
    el.addEventListener('contextmenu', e => e.preventDefault()); el.addEventListener('mousedown', e => { if (!this.on) return; if (this.foot) { if (!this.locked) this.grab(); this.mouse.drag = true; return; } if (this.set.mouse === 'drive') { if (!this.locked) { this.grab(); return; } if (e.button === 0) this.mouse.l = true; if (e.button === 2) this.mouse.r = true; if (e.button === 1) { e.preventDefault(); this.tap('boost'); } this.device = 'mouse'; } else this.mouse.drag = true; });
    document.addEventListener('pointerlockchange', () => { this.lockAt = performance.now(); this.mouse.l = this.mouse.r = false; }); this.lockAt = 0; // the first movement after the pointer is taken can be a jump
    addEventListener('mouseup', e => { if (e.button === 0) this.mouse.l = false; if (e.button === 2) this.mouse.r = false; this.mouse.drag = false; });
    addEventListener('mousemove', e => { if (!this.on) return; if (this.foot) { if (this.locked && performance.now() - this.lockAt > 60 || this.mouse.drag) { this.turn.x += clamp(e.movementX, -250, 250); this.turn.y += clamp(e.movementY, -250, 250); } return; } if (this.set.mouse === 'drive') { if (this.locked && performance.now() - this.lockAt > 60 && Math.abs(e.movementX) < 250) { this.mouse.x = clamp(this.mouse.x - e.movementX / 420 * this.set.mouseSens, -1, 1); if (Math.abs(e.movementX) > 2) this.device = 'mouse'; } } else if (this.mouse.drag) { this.look.x = clamp(this.look.x - e.movementX * .0042, -2.6, 2.6); this.look.y = clamp(this.look.y - e.movementY * .003, -.6, .6); this.lookHold = 1.2; } });
    el.addEventListener('wheel', e => { if (!this.on) return; if (this.set.mouse === 'drive' && this.locked) this.tap(e.deltaY < 0 ? 'up' : 'down'); }, {passive: true});
    addEventListener('gamepadconnected', e => { this.device = 'pad'; this.found?.(e.gamepad); }); addEventListener('gamepaddisconnected', () => { this.device = 'keyboard'; this.gone?.(); });
  }
  get locked() { return document.pointerLockElement === this.el; }
  grab() { try { this.el.requestPointerLock()?.catch?.(() => 0); } catch {} }
  free() { if (document.pointerLockElement) document.exitPointerLock(); }
  start() { this.on = true; this.steer = this.thr = this.brk = 0; this.mouse.x = 0; this.down = {}; this.look.x = this.look.y = 0; this.padWas = []; }
  stop() { this.on = false; this.down = {}; this.free(); this.quiet(); }
  pad() { const l = navigator.getGamepads?.() || []; let best = null; for (const p of l) if (p && p.connected && (!best || p.timestamp > best.timestamp)) best = p; return best; }
  // a wheel is set up by hand: which axis steers, which are the pedals
  wheelOf(p) { return this.set.wheel && p && this.set.wheel.id === p.id ? this.set.wheel : null; }
  // dt; car: for how far the front wheels are worth turning at this speed
  read(dt, car) {
    const o = this.out ||= {}, D = this.down, p = this.pad(), S = car.spec, v = Math.max(car.speed, 1), fast = clamp((S.peakA * 1.25 + S.wheelbase * 11 / (v * v)) / S.steerMax, .1, 1); o.up = o.dn = 0; let steer = null, thr = 0, brk = 0, hb = 0, boost = 0, lx = 0, ly = 0, back = !!D.back; this.now = null;
    if (p) {
      const w = this.wheelOf(p), b = p.buttons, B = i => b[i]?.pressed || b[i]?.value > .5; if (w) { const ax = i => p.axes[i] ?? 0; this.now = -(ax(w.steer) - w.mid) / (w.span || 1); thr = clamp((ax(w.thr) - w.thr0) / (w.thr1 - w.thr0), 0, 1); brk = clamp((ax(w.brk) - w.brk0) / (w.brk1 - w.brk0), 0, 1); if (thr < .03) thr = 0; if (brk < .03) brk = 0; steer = clamp(this.now * this.set.steerSens, -1, 1); if (Math.abs(this.now) > .04 || thr + brk > .1) this.device = 'pad'; if (this.device !== 'pad') { steer = null; } }
      else {
        const std = p.mapping === 'standard' || p.axes.length >= 4, dz = this.set.dead, x = p.axes[0] || 0, m = Math.abs(x) < dz ? 0 : (Math.abs(x) - dz) / (1 - dz) * Math.sign(x); if (std) { thr = b[7]?.value || 0; brk = b[6]?.value || 0; hb = B(0) ? 1 : 0; } if (Math.abs(m) > .15 || thr > .1 || brk > .1 || hb) this.device = 'pad'; if (this.device === 'pad') { const c = Math.sign(m) * Math.abs(m) ** 1.55, k = .30 + .70 * Math.min(1, fast * 1.25); steer = clamp(-c * Math.min(1, k * this.set.steerSens), -1, 1); lx = p.axes[2] || 0; ly = p.axes[3] || 0; if (Math.hypot(lx, ly) < .16) lx = ly = 0; back ||= B(1); } }
      const P = w?.buttons || PAD; for (const k in P) { const is = B(P[k]), was = this.padWas[P[k]]; if (is && !was && k !== 'handbrake' && k !== 'back') this.tap(k); } this.padWas = b.map(q => q.pressed || q.value > .5); if (this.device === 'pad') { boost = B(P.boost) ? 1 : 0; hb = B(P.handbrake) ? 1 : 0; }
    }
    if (steer !== null) { const r = this.wheelOf(p) ? 60 : 9; this.steer += clamp(steer - this.steer, -r * dt, r * dt); }
    else if (this.device === 'mouse' && this.set.mouse === 'drive') { this.mouse.x *= Math.exp(-dt * .25); this.steer += (this.mouse.x * Math.min(1, .35 + fast) - this.steer) * Math.min(1, dt * 28); thr = this.mouse.l ? 1 : 0; brk = this.mouse.r ? 1 : 0; }
    else {
      // keys are only on or off, so the hands behind them turn the wheel at the pace of real ones and no further than the tyres can use
      const beta = Math.abs(Math.atan2(car.v[0] * car.R[0] + car.v[2] * car.R[6], Math.max(3, Math.abs(car.forward)))), lim = Math.min(1, fast * this.set.steerSens + beta * 1.3 / S.steerMax), want = ((D.left ? 1 : 0) - (D.right ? 1 : 0)) * lim, back_ = want === 0 || Math.sign(want) !== Math.sign(this.steer) && Math.abs(this.steer) > .02, r = (back_ ? 3.0 : 1.55) * (.35 + .65 * Math.min(1, fast * 1.6)) * this.set.keySpeed; this.steer += clamp(want - this.steer, -r * dt, r * dt);
    }
    // a key or button cannot be half pressed: the foot behind it eases off when the tyres spin or slide, unless switched off (keyFoot)
    if (D.throttle) thr = 1; if (D.brake) brk = 1; if (D.handbrake) hb = 1; if (D.boost) boost = 1; const key = this.device !== 'pad'; if (key && thr && this.set.keyFoot) { const W = car.wheels, spin = Math.max(W[2].slipK, W[3].slipK, (W[0].slipK + W[1].slipK) / 2), side = Math.max(Math.abs(W[2].slipA), Math.abs(W[3].slipA)); thr = clamp(1 - Math.max(0, spin - .10) * 5 - Math.max(0, side - .13) * 4, .12, 1); } this.thr = key ? this.thr + clamp(thr - this.thr, -9 * dt, 5 * dt) : thr; this.brk = key ? this.brk + clamp(brk - this.brk, -12 * dt, 4.6 * dt) : brk;
    // standing still, the brake becomes reverse
    const fw = car.forward; if (fw < .8 && this.brk > .3 && this.thr < .1 && this.canReverse) this.rev = (this.rev || 0) + dt; else if (this.thr > .15 || fw > 2) this.rev = 0; const rev = this.rev > .35 && fw < 1.5; o.steer = this.steer; o.reverse = rev; o.throttle = rev ? this.brk : this.thr; o.brake = rev ? this.thr : (fw < -.6 && this.thr > .2 ? Math.max(this.brk, this.thr) : this.brk); if (!rev && fw < -.6 && this.thr > .2) o.throttle = 0; o.handbrake = hb; o.boost = boost; o.boostOff = 0;
    if (this.device === 'pad' && (lx || ly || this.padLook)) { this.padLook = lx || ly; const k = Math.min(1, dt * 10); this.look.x += (-lx * 1.7 - this.look.x) * k; this.look.y += (-ly * .4 - this.look.y) * k; } else if (!this.mouse.drag && (this.lookHold = (this.lookHold || 0) - dt) < 0) { const k = Math.exp(-dt * 5); this.look.x *= k; this.look.y *= k; } this.back = back; return o;
  }
  // on foot: mouse or right stick to look, W A S D or the left stick to walk, arrows walk and turn
  foot = false; turn = {x: 0, y: 0};
  steps(dt) {
    const h = k => this.held.has(k) ? 1 : 0, o = this.legs ||= {}, p = this.pad(), m = .0022 * this.set.mouseSens; o.ahead = Math.max(h('KeyW'), h('ArrowUp')) - Math.max(h('KeyS'), h('ArrowDown')); o.right = h('KeyD') - h('KeyA'); o.run = h('ShiftLeft') || h('ShiftRight'); o.turn = this.turn.x * m + (h('ArrowRight') - h('ArrowLeft')) * 2.1 * dt; o.tilt = this.turn.y * m; this.turn.x = this.turn.y = 0; if (o.ahead || o.right || h('ArrowLeft') || h('ArrowRight')) this.device = 'keyboard';
    if (p) { const D = this.set.dead + .06, s = i => { const v = p.axes[i] || 0; return Math.abs(v) < D ? 0 : (Math.abs(v) - D) / (1 - D) * Math.sign(v); }, a = [0, 1, 2, 3].map(s), b = p.buttons, B = i => b[i]?.pressed || b[i]?.value > .5; if (a.some(v => v)) this.device = 'pad'; o.right += a[0]; o.ahead -= a[1]; o.turn += a[2] * Math.abs(a[2]) * 2.9 * dt; o.tilt += a[3] * Math.abs(a[3]) * 1.9 * dt; if (B(10) || B(7) || B(2)) o.run = 1; for (const [i, k] of [[0, 'act'], [3, 'act'], [11, 'act'], [9, 'pause'], [8, 'reset'], [12, 'hud']]) if (B(i) && !this.padWas[i]) this.tap(k); this.padWas = b.map(q => q.pressed || q.value > .5); }
    return o;
  }
  // moving through menus with a controller
  menus(now) { const p = this.pad(); if (!p || this.on) return; const B = i => p.buttons[i]?.pressed, y = p.axes[1] || 0, x = p.axes[0] || 0, d = B(12) || y < -.6 ? 'up' : B(13) || y > .6 ? 'down' : B(14) || x < -.6 ? 'left' : B(15) || x > .6 ? 'right' : null; if (d) { if (d !== this.md || now > this.repeat) { this.repeat = now + (d === this.md ? 130 : 380); this.menu(d); } } this.md = d; for (const [i, k] of [[0, 'ok'], [1, 'back'], [9, 'start']]) { if (B(i) && !this.padWas[i]) this.menu(k); } this.padWas = p.buttons.map(q => q.pressed || q.value > .5); }
  rumble(strong, weak, now) { if (!this.set.rumble || this.device !== 'pad' || now < this.rumbleT) return; const a = this.pad()?.vibrationActuator; if (!a) return; if (strong < .02 && weak < .02) { if (this.shaking) this.quiet(); return; } this.shaking = true; this.rumbleT = now + 70; a.playEffect?.('dual-rumble', {duration: 110, strongMagnitude: clamp(strong, 0, 1), weakMagnitude: clamp(weak, 0, 1)})?.catch?.(() => 0); }
  quiet() { this.shaking = false; try { this.pad()?.vibrationActuator?.reset?.()?.catch?.(() => 0); } catch {} }
}
