// A server that is busy for a moment (GitHub Pages answers 503 now and then) must not cost a texture or stop the loading: each file is asked for up to four times, with a longer wait each time.
import * as T from '../view/vendor/three.min.js';
const MOST = 3, wait = n => new Promise(r => setTimeout(r, 350 * 3 ** n)), plain = globalThis.fetch.bind(globalThis);
globalThis.fetch = async (u, o) => {
  for (let n = 0; ; n++) { try { const r = await plain(u, o); if (n >= MOST || r.status < 500 && r.status !== 429) return r; } catch (e) { if (n >= MOST || o?.signal?.aborted) throw e; } await wait(n); }
};
const P = T.TextureLoader.prototype, first = P.load;
P.load = function (url, ok, tell, bad) {
  let t; const ask = n => { const x = first.call(this, url, y => { if (y !== t) { t.image = y.image; t.needsUpdate = true; } ok?.(t); }, tell, e => { if (n >= MOST) bad?.(e); else wait(n).then(() => ask(n + 1)); }); t ||= x; }; ask(0); return t;
};
