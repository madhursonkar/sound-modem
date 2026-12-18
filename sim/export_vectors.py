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
print("vectors written to", OUT)
