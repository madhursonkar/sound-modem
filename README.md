# Sound Modem

Send text between two devices using only sound. One device plays the message through its speaker and the other hears it through its microphone and turns it back into text. No internet, Bluetooth or pairing is needed.

**Live demo:** https://madhursonkar.github.io/sound-modem/

Open the page on two devices. Press **Start listening** on one and **Send as sound** on the other.

![Sound Modem on a laptop](docs/screenshot_laptop.png)

<!-- Demo video: drag the mp4 into this README on GitHub and the link will appear here -->

## How it works

The message becomes a short burst of sound between 2 kHz and 8 kHz using OFDM, the same idea used in Wi-Fi and 4G.

```
text -> CRC-32 -> scramble -> convolutional code -> interleave -> QPSK -> OFDM -> chirp + packet -> speaker
mic -> find chirp -> channel estimate -> equalise -> track clock drift -> soft bits -> Viterbi -> check CRC -> text
```

**Transmitter**

1. A CRC-32 is added to the message so the receiver can tell if anything went wrong.
2. The bits are scrambled so long runs of 0s or 1s do not produce strong tones.
3. A rate 1/2 convolutional code (K = 7, generators 133 and 171 octal) adds redundancy that the receiver uses to fix errors.
4. The coded bits are interleaved so a burst of errors on a few bad frequencies gets spread out.
5. Pairs of bits are mapped to QPSK points with Gray coding.
6. Each OFDM symbol carries 496 data subcarriers and 17 pilots. A real-valued IFFT of size 4096 is used, so the output is real audio and can be played directly.
7. A cyclic prefix of 2048 samples is added to every symbol to absorb room echoes.
8. The packet starts with a 2 to 8 kHz chirp for synchronisation, then a training symbol, then a header that holds the message length (repeated 7 times), then the data.

**Receiver**

1. The chirp is found with a matched filter computed through the FFT. A normalised correlation score rejects false detections from speech and noise.
2. The training symbol gives the channel response of the room at every subcarrier.
3. Each subcarrier is equalised with a single complex division.
4. The sample clocks of a phone and a laptop never match exactly, so the phase of the pilots slowly rotates during a packet. The receiver fits one drift rate across the whole packet and removes it.
5. Soft bits are weighted by how strong each subcarrier was, so weak frequencies count for less.
6. A soft Viterbi decoder recovers the bits and the CRC confirms the message.

## Parameters

| Parameter | Value |
|---|---|
| Sample rate | 48 kHz (other rates are resampled) |
| FFT size N | 4096 |
| Cyclic prefix | 2048 samples (42.7 ms) |
| Band | 2 to 8 kHz (bins 172 to 684) |
| Data subcarriers | 496 |
| Pilots | 17 (every 32 bins) |
| Modulation | QPSK |
| Code | rate 1/2, K = 7 convolutional, soft Viterbi |
| Symbol duration | 128 ms |
| Raw bit rate | about 7.7 kbit/s |
| Bit rate after coding | about 3.9 kbit/s |

## Why these numbers

The first version used N = 1024 with a short cyclic prefix. It worked at 0.5 m but failed at 1 m. I measured the impulse response of my room and found that at 2 m, 67.7% of the echo energy arrived after 5.3 ms and 22% arrived after 42.7 ms. Any echo longer than the cyclic prefix leaks into the next symbol (ISI) and breaks the orthogonality of the subcarriers (ICI). Increasing N to 4096 and the cyclic prefix to 2048 samples fixed this up to 1.5 m.

Comb pilots spaced 8 bins apart could not follow such long echoes either, so a full training symbol is used for the channel estimate and the pilots are only used to track clock drift.

## Results

Real tests between a phone speaker and a laptop microphone in a normal room:

| Setup | 0.5 m | 1 m | 1.5 m | 2 m |
|---|---|---|---|---|
| N = 1024 | OK | 0/3 | | 0/2 |
| N = 4096, CP = 1024 | | OK | | 0/4 |
| N = 4096, CP = 2048 | | 3/3 | 1/1 | 0/4 |

Reliable range is about 1 to 1.5 m. Live decoding in the browser gives a chirp match of 67 to 71% and an SNR of 7 to 12 dB, while false detections score only 11 to 16%.

## Project layout

```
sim/     Python model of the full modem, channel simulation and room tests
core/    C++17 version of the modem, tests against Python vectors, command line tools
web/     Web app (WebAssembly modem, AudioWorklet mic capture, live waterfall)
.github/ GitHub Actions workflow that deploys web/ to GitHub Pages
```

The modem was first built and tested in Python. It was then ported to C++, checked against test vectors exported from Python and compiled to WebAssembly with Emscripten for the browser.

## Build

**Python simulation**

```bash
cd sim
pip install numpy scipy matplotlib soundfile pyroomacoustics
python make_wav.py "Hello"
python decode_wav.py packet.wav
```

**C++ and tests**

```bash
cd core
cmake -B build
cmake --build build
./build/test_part1 && ./build/test_part2 && ./build/test_part3 && ./build/test_part4
./build/modem_tx "Hello" hello.wav
./build/modem_rx hello.wav
```

**Web app**

Needs the Emscripten SDK.

```bash
./core/build_wasm.sh
cd web
python3 -m http.server 8000
```

Open http://localhost:8000. The microphone only works on localhost or HTTPS.

## Tech used

Python (NumPy, SciPy, pyroomacoustics), C++17, CMake, Emscripten and WebAssembly, Web Audio API (AudioWorklet, AnalyserNode), Web Workers, GitHub Actions and GitHub Pages.
