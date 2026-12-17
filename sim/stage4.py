import numpy as np
from packet import build_packet, decode_packet
from channel import add_echo, add_awgn, add_clock_offset, add_room, add_delay
from fec import conv_encode
from framing import text_to_bits, add_crc, scramble

message = "Hello from the sound modem! This text went through echoes, clock drift and noise, and came out right."

def channel (packet, snr_db, ppm=50) :
    rx = add_echo(add_echo(packet, 96, 0.5), 192, 0.3)
    rx = np.concatenate([np.zeros(4000), rx, np.zeros(4000)])
    rx = add_clock_offset(rx, ppm)
    return add_awgn(rx, snr_db)

packet = build_packet(message)
print("message:", len(message), "characters, packet:", round(len(packet) / 48000, 2), "s")
print()

text, info = decode_packet(channel(packet, 10))
print("SNR 10 dB ->", "CRC OK" if info.get("crc_ok") else "CRC FAILED")
print("received:", text)
print()

true_coded = conv_encode(scramble(add_crc(text_to_bits(message))))

print(" SNR   raw bit errors (before Viterbi)   packets OK")
for snr in [15, 10, 6, 4, 2, 0, -2] :
    ok = 0
    raw = []
    for trial in range(10) :
        text, info = decode_packet(channel(packet, snr))
        if not info["header_ok"] :
            continue
        raw.append(np.mean((info["coded_soft"] < 0).astype(int) != true_coded))
        ok += int(info["crc_ok"])
    raw_text = f"{100 * np.mean(raw):5.1f} %" if raw else "  header lost"
    print(f"{snr:4d}   {raw_text:>30s}        {ok}/10")

print()
rooms = [(0.35, [3.5, 2.5, 1.2], "far, echoey"), (0.35, [1.8, 1.3, 1.4], "near, echoey"),
         (0.6, [3.5, 2.5, 1.2], "far, absorbing"), (0.6, [1.8, 1.3, 1.4], "near, absorbing")]
for absorption, mic, name in rooms :
    ok = 0
    for trial in range(3) :
        out, rir = add_room(add_delay(packet, 4000), [5, 4, 3], [1, 1, 1.5], mic, absorption)
        text, info = decode_packet(add_awgn(np.concatenate([out, np.zeros(4000)]), 25))
        ok += int(bool(info.get("crc_ok")))
    print(f"room {name:16s}: {ok}/3 packets OK")