import sys
import numpy as np
import soundfile as sf
import matplotlib.pyplot as plt
from scipy.signal import correlate
from sync import make_chirp
from params import FS
from decode_wav import load

def make_test_file () :
    chirp = make_chirp() * 0.5
    silence = np.zeros(FS)
    audio = np.concatenate([silence, chirp, silence, chirp, silence, chirp, silence])
    sf.write("room_test.wav", audio, FS, subtype="PCM_16")
    print("wrote room_test.wav: three chirps with 1 s of silence after each")

def analyse (audio) :
    chirp = make_chirp()
    corr = correlate(audio, chirp, mode='valid', method='fft') ** 2
    window = FS // 2
    profiles = []
    search = np.copy(corr)
    for i in range(3) :
        peak = np.argmax(search)
        profiles.append(corr[peak : peak + window])
        search[max(0, peak - FS // 2) : peak + FS // 2] = 0
    length = min(len(p) for p in profiles)
    h = np.mean([p[:length] for p in profiles], axis=0)

    total = np.sum(h)
    print("echo energy arriving later than:")
    for cp in [256, 512, 1024, 2048] :
        print(f"   {cp:5d} samples ({1000 * cp / FS:5.1f} ms): {100 * np.sum(h[cp:]) / total:5.1f} %")

    plt.figure(figsize=(10, 3))
    plt.plot(np.arange(len(h)) / FS * 1000, 10 * np.log10(h / np.max(h) + 1e-12))
    for cp, c in [(256, 'red'), (1024, 'orange'), (2048, 'green')] :
        plt.axvline(1000 * cp / FS, color=c, linestyle='--', label=f'CP {cp} samples')
    plt.ylim(-50, 2)
    plt.xlabel("time after direct sound (ms)")
    plt.ylabel("dB")
    plt.title("Echo profile of your room")
    plt.legend()
    plt.show()

if __name__ == "__main__" :
    if len(sys.argv) > 1 and sys.argv[1] == "make" :
        make_test_file()
    else :
        analyse(load(sys.argv[1] if len(sys.argv) > 1 else "room_recording.wav"))