import numpy as np
from prng import prbs, permutation
from qpsk import bits_to_symbol, symbols_to_bits
from params import PILOT_VALUES, TRAIN_VALUES

OUT = "../core/tests/vectors/"
import os
os.makedirs(OUT, exist_ok=True)

def save_ints (name, values) :
    np.savetxt(OUT + name, np.asarray(values, dtype=int), fmt="%d")

def save_complex (name, values) :
    values = np.asarray(values)
    np.savetxt(OUT + name, np.column_stack([values.real, values.imag]), fmt="%.17g")

save_ints("prbs_789.txt", prbs(789, 1000))
save_ints("perm_321.txt", permutation(1000, 321))

bits = prbs(42, 400)
save_ints("qpsk_bits.txt", bits)
save_complex("qpsk_symbols.txt", bits_to_symbol(bits))

save_complex("pilot_values.txt", PILOT_VALUES)
save_complex("train_values.txt", TRAIN_VALUES)

x = bits_to_symbol(prbs(7, 2 * 4096))
save_complex("fft_in.txt", x)
save_complex("fft_out.txt", np.fft.fft(x))
save_complex("ifft_out.txt", np.fft.ifft(x))
from framing import text_to_bits, add_crc, scramble, interleave, make_header
from fec import conv_encode
from ofdm_tx import transmit_packet
from sync import make_chirp

message = "Hello from the sound modem! This text went through a real room and came out right."
payload = text_to_bits(message)
save_ints("tx_payload_bits.txt", payload)
save_ints("tx_crc_bits.txt", add_crc(payload))
save_ints("tx_scrambled_bits.txt", scramble(add_crc(payload)))
save_ints("tx_coded_bits.txt", conv_encode(scramble(add_crc(payload))))
save_ints("tx_interleaved_bits.txt", interleave(conv_encode(scramble(add_crc(payload)))))
save_ints("tx_header_bits.txt", make_header(len(payload) // 8))
np.savetxt(OUT + "tx_chirp.txt", make_chirp(), fmt="%.17g")

from packet import build_packet
np.savetxt(OUT + "tx_packet.txt", build_packet(message), fmt="%.17g")
from channel import add_echo, add_clock_offset
from sync import find_packet
from ofdm_rx import receive
from packet import soft_bits
from params import DATA_BINS, USED_BINS

rx = add_echo(add_echo(build_packet(message), 96, 0.5), 192, 0.3)
rx = np.concatenate([np.zeros(5000), rx, np.zeros(8000)])
rx = add_clock_offset(rx, 40)
rx = rx + 0.01 * np.std(rx) * prbs(99, len(rx)) * 2 - 0.01 * np.std(rx)
np.savetxt(OUT + "rx_signal.txt", rx, fmt="%.17g")

start, peak, strength, corr = find_packet(rx)
np.savetxt(OUT + "rx_sync.txt", [start, peak, strength], fmt="%.17g")

n_symbols = (224 + len(interleave(conv_encode(scramble(add_crc(payload)))))) // 2
for name, track in [("notrack", False), ("track", True)] :
    symbols, H, slopes = receive(rx[start:], n_symbols, track)
    save_complex(f"rx_symbols_{name}.txt", symbols)
    save_complex(f"rx_H_{name}.txt", H[USED_BINS])
    np.savetxt(OUT + f"rx_slopes_{name}.txt", slopes, fmt="%.17g")
    np.savetxt(OUT + f"rx_soft_{name}.txt", soft_bits(symbols, H), fmt="%.17g")
np.savetxt(OUT + "rx_n_symbols.txt", [n_symbols], fmt="%d")
from packet import decode_packet
from fec import viterbi_decode
from framing import deinterleave

text, info = decode_packet(rx)
np.savetxt(OUT + "dec_info.txt", [int(info["header_ok"]), int(info["crc_ok"]), info["n_bytes"]], fmt="%d")
np.savetxt(OUT + "dec_coded_soft.txt", info["coded_soft"], fmt="%.17g")
save_ints("dec_viterbi_bits.txt", viterbi_decode(info["coded_soft"]))
open(OUT + "dec_text.txt", "w").write(text)

noisy = (1 - 2 * conv_encode(prbs(11, 300))).astype(float) + 0.9 * (2 * prbs(12, 612) - 1) * (prbs(13, 612) * 1.3)
np.savetxt(OUT + "vit_in.txt", noisy, fmt="%.17g")
save_ints("vit_out.txt", viterbi_decode(noisy))
save_ints("vit_true.txt", prbs(11, 300))
print("vectors written to", OUT)
