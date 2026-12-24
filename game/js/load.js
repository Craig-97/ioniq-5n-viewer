// Fetches a file of the game, packed if it can be: name.gz next to it holds the same bytes, made by test/pack.mjs. Unpacks while it loads.
// tell(MB) counts unpacked megabytes. Some servers unpack .gz themselves, so the first bytes decide.
const packs = typeof DecompressionStream !== 'undefined';
async function read(r, tell) {
  if (!r.body) return r.arrayBuffer();
  const raw = r.body.getReader(), first = await raw.read(); if (first.done) return new ArrayBuffer(0);
  const gz = first.value[0] === 0x1f && first.value[1] === 0x8b; let sent = false;
  let s = new ReadableStream({async pull(c) { if (!sent) { sent = true; c.enqueue(first.value); return; } const {done, value} = await raw.read(); if (done) c.close(); else c.enqueue(value); }, cancel: e => raw.cancel(e)});
  if (gz) s = s.pipeThrough(new DecompressionStream('gzip'));
  const rd = s.getReader(), P = []; let n = 0; for (;;) { const {done, value} = await rd.read(); if (done) break; P.push(value); n += value.length; tell?.(n / 1e6); } return new Blob(P).arrayBuffer();
}
export async function load(url, tell) {
  url = String(url); if (packs) try { const r = await fetch(url + '.gz'); if (r.ok) return await read(r, tell); } catch { /* the plain file then */ }
  const r = await fetch(url); if (!r.ok) throw Error(url.split('/').pop() + ' ' + r.status); return read(r, tell);
}
