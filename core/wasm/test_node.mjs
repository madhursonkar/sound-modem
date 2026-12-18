import { readFileSync } from "fs";
import createModem from "../../web/modem.js";

function readWav (path) {
    const buf = readFileSync(path);
    const view = new DataView(buf.buffer, buf.byteOffset, buf.byteLength);
    let pos = 12, channels = 1, rate = 48000, bits = 16;
    while (pos + 8 <= buf.length) {
        const id = buf.toString("ascii", pos, pos + 4);
        const size = view.getUint32(pos + 4, true);
        if (id === "fmt ") {
            channels = view.getUint16(pos + 10, true);
            rate = view.getUint32(pos + 12, true);
            bits = view.getUint16(pos + 22, true);
        } else if (id === "data") {
            if (bits !== 16) throw new Error("only 16-bit WAV is supported");
            const frames = Math.floor(size / (2 * channels));
            const samples = new Float32Array(frames);
            for (let i = 0; i < frames; i++)
                samples[i] = view.getInt16(pos + 8 + i * 2 * channels, true) / 32768;
            return { samples, rate };
        }
        pos += 8 + size + (size % 2);
    }
    throw new Error("no data chunk in " + path);
}

const modem = await createModem();

const message = "Encoded and decoded by WebAssembly in Node.";
const packet = modem.encode(message);
const audio = new Float32Array(packet.length + 48000);
audio.set(packet, 24000);
let t0 = performance.now();
let r = modem.decode(audio, modem.sampleRate());
console.log(`round trip: ${r.crcOk ? "CRC OK" : "FAILED"}  "${r.text}"  (${(performance.now() - t0).toFixed(0)} ms)`);

for (const path of process.argv.slice(2)) {
    const { samples, rate } = readWav(path);
    t0 = performance.now();
    r = modem.decode(samples, rate);
    const result = !r.headerOk ? "header could not be read" : (r.crcOk ? "CRC OK" : "CRC FAILED");
    console.log(`${path}: ${rate} Hz, ${result}  "${r.text}"  (${(performance.now() - t0).toFixed(0)} ms)`);
}
