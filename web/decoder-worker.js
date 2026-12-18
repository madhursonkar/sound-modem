import createModem from "./modem.js";

const MIN_QUALITY = 0.3;
const DECODE_EVERY = 0.4;
const MAX_SECONDS = 6;

let modem = null;
let rate = 48000;
let buffer = new Float32Array(0);
let sinceDecode = 0;

function append (chunk) {
    const out = new Float32Array(buffer.length + chunk.length);
    out.set(buffer);
    out.set(chunk, buffer.length);
    buffer = out;
    const max = MAX_SECONDS * rate;
    if (buffer.length > max) buffer = buffer.slice(buffer.length - max);
}

function dropUntil (index48) {
    const index = Math.min(buffer.length, Math.max(0, Math.round(index48 * rate / 48000)));
    buffer = buffer.slice(index);
}

function level (chunk) {
    let sum = 0;
    for (let i = 0; i < chunk.length; i++) sum += chunk[i] * chunk[i];
    return Math.sqrt(sum / chunk.length);
}

function report (r, ms) {
    postMessage({
        type: "packet", ok: r.headerOk && r.crcOk, headerOk: r.headerOk, text: r.text,
        quality: r.quality, snr: r.snr, points: r.points, ms,
    });
}

function tryDecode () {
    const have48 = buffer.length * 48000 / rate;
    if (have48 < modem.minSamples()) return;

    const t0 = performance.now();
    const r = modem.decode(buffer, rate);
    const ms = performance.now() - t0;

    if (r.quality < MIN_QUALITY) {
        dropUntil(have48 - modem.chirpLength());
        return;
    }
    if (!r.headerOk) {
        if (r.peak + modem.minSamples() < have48) {
            report(r, ms);
            dropUntil(r.peak + modem.chirpLength());
        }
        return;
    }
    if (r.end > have48) return;
    report(r, ms);
    dropUntil(r.end);
}

onmessage = async (e) => {
    const msg = e.data;
    if (msg.type === "init") {
        rate = msg.rate;
        modem = await createModem();
        postMessage({ type: "ready" });
    } else if (msg.type === "samples" && modem) {
        append(msg.samples);
        postMessage({ type: "level", value: level(msg.samples) });
        sinceDecode += msg.samples.length / rate;
        if (sinceDecode >= DECODE_EVERY) {
            sinceDecode = 0;
            tryDecode();
        }
    }
};
