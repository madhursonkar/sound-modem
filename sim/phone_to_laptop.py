import sys
import csv
from audio_io import record
from params import N
from decode_wav import load, report

distance = sys.argv[1] if len(sys.argv) > 1 else "?"
print("recording 8 s ... play packet.wav on the phone now")
record("recording.wav", 8)
audio = load("recording.wav")
text, info = report(audio, show_plots=False)

ok = info is not None and info.get("crc_ok", False)
strength = round(info["strength"], 1) if info is not None else 0
with open("results.csv", "a", newline="") as f :
    csv.writer(f).writerow([N, "phone->laptop", distance, ok, strength, round(float(max(abs(audio))), 3)])
print("saved to results.csv")