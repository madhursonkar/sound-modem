import numpy as np
import matplotlib.pyplot as plt
from bits_gen import gen_bits
from qpsk import bits_to_symbol, symbols_to_bits, plot_constellation
from ofdm_tx import transmit
from ofdm_rx import receive
from params import FS, N, NCP, USED_BINS, PILOT_BINS, DATA_BINS

bits = gen_bits(1000)
symbols = bits_to_symbol(bits)
signal = transmit(symbols)

n_ofdm = len(signal) // (N + NCP) - 1
print("QPSK symbols      :", len(symbols))
print("OFDM symbols      :", n_ofdm)
print("signal samples    :", len(signal), "=", round(1000 * len(signal) / FS, 1), "ms of audio")

received = signal

rx_symbols, channel, slopes = receive(received, len(symbols))
bits_out = symbols_to_bits(rx_symbols)

print("bit errors        :", np.sum(bits != bits_out))
print("max |H - 1|       :", np.max(np.abs(channel[USED_BINS] - 1)))

first = signal[N + NCP : 2 * (N + NCP)]
plt.figure(figsize=(10, 3))
plt.plot(np.arange(len(first)) / FS * 1000, first)
plt.axvspan(0, NCP / FS * 1000, color='orange', alpha=0.2, label='cyclic prefix')
plt.xlabel("time (ms)")
plt.title("One OFDM symbol in time")
plt.legend()
plt.show()

X = np.fft.fft(first[NCP:])
freqs = np.arange(N // 2) * FS / N / 1000
plt.figure(figsize=(10, 3))
plt.plot(freqs, np.abs(X[: N // 2]))
plt.xlabel("frequency (kHz)")
plt.title("Spectrum: energy only between 2 and 8 kHz")
plt.show()

plot_constellation(rx_symbols)