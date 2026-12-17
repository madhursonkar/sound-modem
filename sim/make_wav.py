import sys
import numpy as np
import soundfile as sf
from packet import build_packet
from params import FS

message = "Hello from the sound modem! This text went through a real room and came out right."
if len(sys.argv) > 1 :
    message = sys.argv[1]

packet = build_packet(message)
silence = np.zeros(FS // 2)
audio = np.concatenate([silence, packet, silence])
sf.write("packet.wav", audio, FS, subtype="PCM_16")
print("wrote packet.wav:", round(len(audio) / FS, 2), "s,", len(message), "characters")
print("message:", message)