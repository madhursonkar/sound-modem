from audio_io import play_and_record
from measure_room import make_test_file, analyse
from decode_wav import load

make_test_file()
play_and_record("room_test.wav", "room_recording.wav")
print("saved room_recording.wav")
analyse(load("room_recording.wav"))