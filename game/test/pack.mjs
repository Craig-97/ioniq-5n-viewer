// packs the large files of the game: node game/test/pack.mjs; with the word check it only says whether every packed file still matches
import fs from 'fs'; import zlib from 'zlib'; import {fileURLToPath} from 'url';
const A = fileURLToPath(new URL('../assets/', import.meta.url)), check = process.argv[2] === 'check'; let a = 0, b = 0, bad = 0;
const files = [...fs.readdirSync(A), ...fs.readdirSync(A + 'cars').map(f => 'cars/' + f)].filter(f => /\.(glb|bin)$/.test(f));
for (const f of files) { const d = fs.readFileSync(A + f), p = A + f + '.gz', same = fs.existsSync(p) && zlib.gunzipSync(fs.readFileSync(p)).equals(d); if (!same) { if (check) { bad++; console.log('out of date', f); } else fs.writeFileSync(p, zlib.gzipSync(d, {level: 9})); } a += d.length; if (fs.existsSync(p)) b += fs.statSync(p).size; }
console.log(files.length, 'files', (a / 1e6).toFixed(1), 'MB, packed', (b / 1e6).toFixed(1), 'MB', bad ? bad + ' out of date' : 'all match'); if (bad) process.exit(1);
