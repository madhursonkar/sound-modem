from audio_io import play_and_record
from decode_wav import load, report

play_and_record("packet.wav", "recording.wav")
print("saved recording.wav")
report(load("recording.wav"))