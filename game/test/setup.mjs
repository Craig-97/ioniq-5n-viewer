// loads the circuit for tests without graphics
import fs from 'fs'; import path from 'path'; import {fileURLToPath} from 'url'; import {execFileSync} from 'child_process';
import {Ground, Lap} from '../js/ground.js';
const here = path.dirname(fileURLToPath(import.meta.url)), own = path.join(here, '../assets/circuit.bin'); export const assets = fs.existsSync(own) ? path.join(here, '../assets/') : path.join(here, '../../web/site/assets/');
const b = fs.readFileSync(assets + 'circuit.bin'); export const buf = b.buffer.slice(b.byteOffset, b.byteOffset + b.length);
const pix = execFileSync('ffmpeg', ['-loglevel', 'error', '-i', assets + 'circuit_class.jpg', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-'], {maxBuffer: 1 << 26});
export const ground = new Ground(buf, pix, 1024), lap = new Lap(buf);
