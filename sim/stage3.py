import numpy as np
import matplotlib.pyplot as plt
from bits_gen import gen_bits
from qpsk import bits_to_symbol, symbols_to_bits, plot_constellation
from ofdm_tx import transmit_packet
from ofdm_rx import receive
from channel import add_echo, add_delay, add_awgn, add_room
from sync import find_packet
from params import FS, CHIRP_LEN, GAP

bits = gen_bits(4480)
symbols = bits_to_symbol(bits)
packet = transmit_packet(symbols)

def test (received, title, true_peak=None) :
    start, peak, strength, corr = find_packet(received)
    rx, H = receive(received[start:], len(symbols))
    errors = np.sum(symbols_to_bits(rx) != bits)
    extra = "" if true_peak is None else f"  (true {true_peak})"
    print(f"{title:38s} chirp found at {peak}{extra}  strength {strength:6.1f}  bit errors: {errors} / {len(bits)}")
    return rx, corr

delay = np.random.randint(2000, 20000)
rx_A = add_awgn(add_delay(packet, delay), 10)
rx_A_sym, corr_A = test(rx_A, "A: unknown delay + SNR 10 dB", delay)

delay = np.random.randint(2000, 20000)
rx_B = add_awgn(add_delay(add_echo(add_echo(packet, 96, 0.5), 192, 0.3), delay), 10)
test(rx_B, "B: delay + echoes + SNR 10 dB", delay)

delay = np.random.randint(2000, 20000)
rx_C = add_awgn(add_delay(packet, delay), -5)
test(rx_C, "C: delay + SNR -5 dB", delay)

room_out, rir = add_room(add_delay(packet, 5000), [5, 4, 3], [1, 1, 1.5], [3.5, 2.5, 1.2], 0.35)
rx_D = add_awgn(room_out, 20)
rx_D_sym, corr_D = test(rx_D, "D: simulated room + SNR 20 dB")

plt.figure(figsize=(10, 3))
plt.plot(np.abs(corr_A))
plt.title("A: correlation with the chirp (one sharp peak = packet start)")
plt.xlabel("sample")
plt.show()

plt.figure(figsize=(10, 3))
plt.plot(np.arange(len(rir)) / FS * 1000, rir)
plt.axvline(256 / FS * 1000, color='red', linestyle='--', label='CP length')
plt.title("D: room impulse response")
plt.xlabel("time (ms)")
plt.legend()
plt.show()

plot_constellation(rx_D_sym)
