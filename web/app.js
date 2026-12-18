import createModem from "./modem.js";

const FS = 48000;
const status = document.getElementById("status");
const message = document.getElementById("message");
const playButton = document.getElementById("play");
const downloadButton = document.getElementById("download");
const fileInput = document.getElementById("file");
const result = document.getElementById("result");

let modem = null;
let ctx = null;

function audioContext () {
    if (!ctx) ctx = new AudioContext({ sampleRate: FS });
    return ctx;
}

function makeAudio (text) {
    const packet = modem.encode(text);
    const audio = new Float32Array(packet.length + FS);
    audio.set(packet, FS / 2);
    return audio;
}

function makeWav (samples) {
    const buffer = new ArrayBuffer(44 + samples.length * 2);
    const view = new DataView(buffer);
    const writeText = (pos, text) => { for (let i = 0; i < text.length; i++) view.setUint8(pos + i, text.charCodeAt(i)); };
    writeText(0, "RIFF");
    view.setUint32(4, 36 + samples.length * 2, true);
    writeText(8, "WAVE");
    writeText(12, "fmt ");
    view.setUint32(16, 16, true);
    view.setUint16(20, 1, true);
    view.setUint16(22, 1, true);
    view.setUint32(24, FS, true);
    view.setUint32(28, FS * 2, true);
    view.setUint16(32, 2, true);
    view.setUint16(34, 16, true);
    writeText(36, "data");
    view.setUint32(40, samples.length * 2, true);
    for (let i = 0; i < samples.length; i++) {
        const v = Math.max(-1, Math.min(1, samples[i]));
        view.setInt16(44 + i * 2, Math.round(v * 32767), true);
    }
    return new Blob([buffer], { type: "audio/wav" });
}

playButton.onclick = async () => {
    const text = message.value;
    if (!text) return;
    const c = audioContext();
    await c.resume();
    const audio = makeAudio(text);
    const buffer = c.createBuffer(1, audio.length, FS);
    buffer.copyToChannel(audio, 0);
    const source = c.createBufferSource();
    source.buffer = buffer;
    source.connect(c.destination);
    source.start();
    status.textContent = `Playing ${(audio.length / FS).toFixed(2)} s of sound ...`;
    source.onended = () => { status.textContent = "Done playing."; };
};

downloadButton.onclick = () => {
    const text = message.value;
    if (!text) return;
    const link = document.createElement("a");
    link.href = URL.createObjectURL(makeWav(makeAudio(text)));
    link.download = "packet.wav";
    link.click();
};

fileInput.onchange = async () => {
    const file = fileInput.files[0];
    if (!file) return;
    result.textContent = "Decoding ...";
    try {
        const decoded = await audioContext().decodeAudioData(await file.arrayBuffer());
        const samples = decoded.getChannelData(0);
        const t0 = performance.now();
        const r = modem.decode(samples, decoded.sampleRate);
        const ms = (performance.now() - t0).toFixed(0);
        if (!r.headerOk) {
            result.innerHTML = `<span class="bad">Header could not be read</span> (chirp strength ${r.strength.toFixed(0)})`;
        } else if (!r.crcOk) {
            result.innerHTML = `<span class="bad">CRC failed</span>\n${r.text}`;
        } else {
            result.innerHTML = `<span class="ok">CRC OK</span> (decoded in ${ms} ms)\n`;
            result.append(r.text);
        }
    } catch (e) {
        result.innerHTML = `<span class="bad">Error:</span> ${e.message}`;
    }
};

createModem().then((m) => {
    modem = m;
    status.textContent = "Modem ready.";
    playButton.disabled = false;
    downloadButton.disabled = false;
    fileInput.disabled = false;
});
