import {Synth} from './synth.js';
registerProcessor('drive', class extends AudioWorkletProcessor { constructor() { super(); this.s = new Synth(sampleRate); this.port.onmessage = e => this.s.set(e.data); } process(_, [o]) { this.s.render(o[0], o[1] || o[0], o[0].length); return true; } });
