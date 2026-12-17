import sys
import numpy as np
import soundfile as sf
import matplotlib.pyplot as plt
from scipy.signal import resample_poly
from packet import decode_packet
from params import FS, N, USED_BINS
from qpsk import plot_constellation

def load (path) :
    audio, fs = sf.read(path)
    if audio.ndim > 1 :
        audio = audio[:, 0]
    if fs != FS :
        audio = resample_poly(audio, FS, fs)
        print("resampled from", fs, "Hz to", FS, "Hz")
    return audio

def report (audio, show_plots=True) :
    print("peak level:", round(np.max(np.abs(audio)), 3), "(should be below 0.99)")
    if np.max(np.abs(audio)) < 1e-3 :
        print("RESULT: recording is silent, check the microphone")
        return None, None
    text, info = decode_packet(audio)
    print("chirp strength:", round(info["strength"], 1))

    if not info["header_ok"] :
        print("RESULT: header could not be read")
    else :
        print("RESULT:", "CRC OK" if info["crc_ok"] else "CRC FAILED")
        print("text:", text)

    if show_plots and info["header_ok"] :
        H = info["H"]
        freqs = np.array(USED_BINS) * FS / N / 1000
        plt.figure(figsize=(10, 3))
        plt.plot(freqs, 20 * np.log10(np.abs(H[USED_BINS]) + 1e-12))
        plt.xlabel("frequency (kHz)")
        plt.ylabel("|H| (dB)")
        plt.title("Speaker + room + mic response")
        plt.show()

        plot_constellation(info["symbols"])
    return text, info

if __name__ == "__main__" :
    report(load(sys.argv[1] if len(sys.argv) > 1 else "recording.wav"))