import createModem from "./modem.js";

const FS = 48000;
const status = document.getElementById("status");
const message = document.getElementById("message");
const playButton = document.getElementById("play");
const downloadButton = document.getElementById("download");
const listenButton = document.getElementById("listen");
const meter = document.querySelector("#meter div");
const log = document.getElementById("log");
const fileInput = document.getElementById("file");
const result = document.getElementById("result");

let modem = null;
let ctx = null;
let listening = null;

function audioContext () {
    if (!ctx) ctx = new AudioContext();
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

function addLog (html, text) {
    const row = document.createElement("div");
    const time = new Date().toLocaleTimeString();
    row.innerHTML = `<span class="time">${time}</span>${html}`;
    if (text) row.append(text);
    log.prepend(row);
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

    const worker = new Worker("decoder-worker.js", { type: "module" });
    worker.onmessage = (e) => {
        const msg = e.data;
        if (msg.type === "ready") {
            status.textContent = `Listening at ${c.sampleRate} Hz ...`;
        } else if (msg.type === "level") {
            meter.style.width = Math.min(100, msg.value * 400) + "%";
        } else if (msg.type === "packet") {
            if (msg.ok) addLog(`<span class="ok">received</span> <span class="time">(match ${(100 * msg.quality).toFixed(0)}%)</span> `, msg.text);
            else addLog(`<span class="bad">${msg.reason}</span> <span class="time">(match ${(100 * msg.quality).toFixed(0)}%)</span>`);
        }
    };
    worker.postMessage({ type: "init", rate: c.sampleRate });
    recorder.port.onmessage = (e) => worker.postMessage({ type: "samples", samples: e.data }, [e.data.buffer]);

    listening = { stream, source, recorder, silent, worker };
    listenButton.textContent = "Stop listening";
}

function stopListening () {
    listening.stream.getTracks().forEach((t) => t.stop());
    listening.source.disconnect();
    listening.recorder.disconnect();
    listening.silent.disconnect();
    listening.worker.terminate();
    listening = null;
    meter.style.width = "0%";
    listenButton.textContent = "Start listening";
    status.textContent = "Stopped listening.";
}

listenButton.onclick = async () => {
    try {
        if (listening) stopListening();
        else await startListening();
    } catch (e) {
        status.textContent = "Could not start the microphone: " + e.message;
    }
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
            result.innerHTML = `<span class="bad">Header could not be read</span>`;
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
    listenButton.disabled = false;
    fileInput.disabled = false;
});
