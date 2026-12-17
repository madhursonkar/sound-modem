import numpy as np
import soundfile as sf
from audio_io import play_and_record

fs = 48000
t = np.arange(2 * fs) / fs
sf.write("tone.wav", 0.3 * np.sin(2 * np.pi * 1000 * t), fs, subtype="PCM_16")
play_and_record("tone.wav", "tone_rec.wav")
rec, fs_rec = sf.read("tone_rec.wav")
if len(rec) == 0 :
    print("recording is empty: the recorder did not capture anything")
else :
    print("recorded at", fs_rec, "Hz, peak:", round(float(np.max(np.abs(rec))), 4))