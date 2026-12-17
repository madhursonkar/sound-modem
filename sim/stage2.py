import numpy as np
import matplotlib.pyplot as plt
from bits_gen import gen_bits
from qpsk import bits_to_symbol, symbols_to_bits
from ofdm_tx import transmit
from ofdm_rx import receive
from channel import add_echo, add_delay, add_awgn
from params import N, NCP, DATA_BINS

def raw_data_bins (signal, n_symbols) :
    L = N + NCP
    out = []
    for m in range(1, len(signal) // L) :
        Y = np.fft.fft(signal[m * L + NCP : (m + 1) * L])
        for k in DATA_BINS :
            out.append(Y[k])
    out = np.array(out)[:n_symbols]
    return out / np.mean(np.abs(out)) * 1.0

def show (a, b, title_a, title_b) :
    fig, ax = plt.subplots(1, 2, figsize=(10, 5))
    for axis, s, t in [(ax[0], a, title_a), (ax[1], b, title_b)] :
        axis.scatter(s.real, s.imag, s=6, alpha=0.6, c='green')
        axis.axhline(0, color='black', linewidth=0.5)
        axis.axvline(0, color='black', linewidth=0.5)
        axis.set_title(t)
        axis.set_aspect('equal')
        axis.grid(True)
    plt.show()

def run (received, title) :
    rx, H = receive(received, len(symbols))
    errors = np.sum(symbols_to_bits(rx) != bits)
    print(f"{title:45s} bit errors: {errors} / {len(bits)}")
    return rx

bits = gen_bits(4480)
symbols = bits_to_symbol(bits)
signal = transmit(symbols)

rx_A = add_echo(add_echo(signal, 96, 0.5), 192, 0.3)
eq_A = run(rx_A, "A: echo 96 + 192 samples (inside CP)")
show(raw_data_bins(rx_A, len(symbols)), eq_A, "A: before dividing by H", "A: after dividing by H")

rx_B = add_echo(signal, 400, 0.5)
eq_B = run(rx_B, "B: echo 400 samples (longer than CP)")
show(raw_data_bins(rx_B, len(symbols)), eq_B, "B: before dividing by H", "B: after dividing by H")

rx_C1 = add_delay(signal, 100)
rx_C2 = add_delay(signal, 400)
eq_C1 = run(rx_C1, "C1: delay 100 samples (less than CP)")
eq_C2 = run(rx_C2, "C2: delay 400 samples (more than CP)")
show(eq_C1, eq_C2, "C1: delay 100", "C2: delay 400")

for snr in [20, 10, 5, 0] :
    run(add_awgn(signal, snr), f"D: noise, SNR = {snr} dB")
show(run(add_awgn(signal, 20), "D: SNR 20 dB (plot)"), run(add_awgn(signal, 5), "D: SNR 5 dB (plot)"),
     "D: SNR 20 dB", "D: SNR 5 dB")

rx_E = add_awgn(add_delay(add_echo(add_echo(signal, 96, 0.5), 192, 0.3), 50), 15)
eq_E = run(rx_E, "E: echo + delay 50 + SNR 15 dB")