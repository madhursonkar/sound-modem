import createModem from "./modem.js";
import { Waterfall } from "./waterfall.js";

const FS = 48000;
const $ = (id) => document.getElementById(id);

const status = $("status");
const message = $("message");
const sendInfo = $("send-info");
const playButton = $("play");
const downloadButton = $("download");
const listenButton = $("listen");
const levelBar = $("level");
const log = $("log");
const logEmpty = $("log-empty");
const fileInput = $("file");
const hint = $("waterfall-hint");
const waterfall = new Waterfall($("waterfall"));

let modem = null;
let ctx = null;
let listening = null;

function audioContext () {
    if (!ctx) ctx = new AudioContext();
    return ctx;
}

function setStatus (text, live = false) {
    status.textContent = text;
    status.classList.toggle("live", live);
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

let infoTimer = null;
function updateSendInfo () {
    clearTimeout(infoTimer);
    infoTimer = setTimeout(() => {
        const text = message.value;
        if (!modem || !text) { sendInfo.textContent = text ? "" : "Type something to send."; return; }
        const bytes = new TextEncoder().encode(text).length;
        const seconds = modem.encode(text).length / FS;
        sendInfo.textContent = `${bytes} bytes, ${seconds.toFixed(1)} s of sound`;
    }, 120);
}

function drawConstellation (canvas, points) {
    const dpr = window.devicePixelRatio || 1;
    const size = 88;
    canvas.width = size * dpr;
    canvas.height = size * dpr;
    const g = canvas.getContext("2d");
    g.scale(dpr, dpr);
    g.strokeStyle = "#24384A";
    g.lineWidth = 1;
    g.beginPath();
    g.moveTo(size / 2, 4); g.lineTo(size / 2, size - 4);
    g.moveTo(4, size / 2); g.lineTo(size - 4, size / 2);
    g.stroke();
    if (!points || points.length === 0) return;
    const scale = size / 2 / 1.6;
    g.fillStyle = "rgba(60, 199, 189, 0.75)";
    for (let i = 0; i + 1 < points.length; i += 2) {
        const x = size / 2 + points[i] * scale;
        const y = size / 2 - points[i + 1] * scale;
        if (x < 0 || x > size || y < 0 || y > size) continue;
        g.fillRect(x - 1, y - 1, 2, 2);
    }
}

function addEntry (r, source) {
    logEmpty.hidden = true;
    const item = document.createElement("li");
    item.className = r.ok ? "arrived" : "arrived failed";

    const plot = document.createElement("canvas");
    plot.setAttribute("aria-hidden", "true");
    drawConstellation(plot, r.headerOk ? r.points : null);

    const body = document.createElement("div");
    const text = document.createElement("div");
    text.className = "text";
    if (r.ok) text.textContent = r.text;
    else if (r.headerOk) text.textContent = "Heard a message but too much of it was damaged to read. Move closer or lower the volume a little.";
    else text.textContent = "Heard a message start but could not read it. Move closer or reduce echo, then send again.";

    const stats = document.createElement("div");
    stats.className = "stats";
    const parts = [new Date().toLocaleTimeString(), source, `chirp match ${(100 * r.quality).toFixed(0)}%`];
    if (r.headerOk && typeof r.snr === "number") parts.push(`signal ${r.snr.toFixed(0)} dB above noise`);
    for (const p of parts) {
        const span = document.createElement("span");
        span.textContent = p;
        stats.append(span);
    }

    body.append(text, stats);
    item.append(plot, body);
    log.prepend(item);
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
    waterfall.connect(c, source);
    waterfall.start();
    hint.hidden = true;
    source.start();
    playButton.disabled = true;
    playButton.textContent = "Sending";
    setStatus(`Sending ${(audio.length / FS).toFixed(1)} s of sound`, true);
    source.onended = () => {
        waterfall.stop();
        playButton.disabled = false;
        playButton.textContent = "Send as sound";
        setStatus(listening ? `Listening at ${(c.sampleRate / 1000).toFixed(1)} kHz` : "Sent", !!listening);
    };
};

downloadButton.onclick = () => {
    const text = message.value;
    if (!text) return;
    const link = document.createElement("a");
    link.href = URL.createObjectURL(makeWav(makeAudio(text)));
    link.download = "message.wav";
    link.click();
};

async function startListening () {
    const c = audioContext();
    await c.resume();
    const stream = await navigator.mediaDevices.getUserMedia({
        audio: { echoCancellation: false, noiseSuppression: false, autoGainControl: false, channelCount: 1 }
    });
    await c.audioWorklet.addModule("recorder-worklet.js");
    const source = c.createMediaStreamSource(stream);
    const recorder = new AudioWorkletNode(c, "recorder");
    const silent = c.createGain();
    silent.gain.value = 0;
    source.connect(recorder);
    recorder.connect(silent);
    silent.connect(c.destination);
    waterfall.connect(c, source);
    waterfall.start();
    hint.hidden = true;

    const worker = new Worker("decoder-worker.js", { type: "module" });
    worker.onmessage = (e) => {
        const msg = e.data;
        if (msg.type === "ready") setStatus(`Listening at ${(c.sampleRate / 1000).toFixed(1)} kHz`, true);
        else if (msg.type === "level") levelBar.style.width = Math.min(100, msg.value * 400) + "%";
        else if (msg.type === "packet") addEntry(msg, "heard live");
    };
    worker.postMessage({ type: "init", rate: c.sampleRate });
    recorder.port.onmessage = (e) => worker.postMessage({ type: "samples", samples: e.data }, [e.data.buffer]);

    listening = { stream, source, recorder, silent, worker };
    listenButton.textContent = "Stop listening";
    listenButton.setAttribute("aria-pressed", "true");
}

function stopListening () {
    listening.stream.getTracks().forEach((t) => t.stop());
    listening.source.disconnect();
    listening.recorder.disconnect();
    listening.silent.disconnect();
    listening.worker.terminate();
    listening = null;
    waterfall.stop();
    levelBar.style.width = "0%";
    listenButton.textContent = "Start listening";
    listenButton.setAttribute("aria-pressed", "false");
    setStatus("Microphone off");
}

listenButton.onclick = async () => {
    try {
        if (listening) stopListening();
        else await startListening();
    } catch (e) {
        setStatus(e.name === "NotAllowedError"
            ? "Microphone access was blocked. Allow it in the browser's site settings, then try again."
            : `The microphone could not start: ${e.message}`);
    }
};

fileInput.onchange = async () => {
    const file = fileInput.files[0];
    if (!file) return;
    setStatus(`Decoding ${file.name}`);
    try {
        const decoded = await audioContext().decodeAudioData(await file.arrayBuffer());
        const t0 = performance.now();
        const r = modem.decode(decoded.getChannelData(0), decoded.sampleRate);
        r.ok = r.headerOk && r.crcOk;
        r.ms = performance.now() - t0;
        addEntry(r, `from ${file.name}`);
        setStatus(listening ? `Listening at ${(audioContext().sampleRate / 1000).toFixed(1)} kHz` : "Microphone off", !!listening);
    } catch (e) {
        setStatus(`${file.name} could not be read as audio: ${e.message}`);
    }
    fileInput.value = "";
};

message.addEventListener("input", updateSendInfo);

createModem().then((m) => {
    modem = m;
    setStatus("Microphone off");
    playButton.disabled = false;
    downloadButton.disabled = false;
    listenButton.disabled = false;
    fileInput.disabled = false;
    updateSendInfo();
});
