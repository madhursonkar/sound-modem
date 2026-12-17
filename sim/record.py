import sys
from audio_io import record

seconds = float(sys.argv[1]) if len(sys.argv) > 1 else 8
print(f"recording {seconds} s ... play packet.wav on the other device now")
record("recording.wav", seconds)
print("saved recording.wav, now run: python decode_wav.py recording.wav")