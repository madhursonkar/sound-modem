import numpy as np
import matplotlib.pyplot as plt
from bits_gen import gen_bits
from qpsk import bits_to_symbol, symbols_to_bits
from ofdm_tx import transmit_packet
from ofdm_rx import receive, block_to_bins, estimate_channel, pilot_phases
from channel import add_awgn, add_clock_offset, add_echo
from sync import find_packet
from params import N, NCP, DATA_BINS, PILOT_BINS

n_ofdm = 60
bits = gen_bits(2 * len(DATA_BINS) * n_ofdm)
symbols = bits_to_symbol(bits)
packet = transmit_packet(symbols)
print("packet length:", round(len(packet) / 48000, 2), "s,", n_ofdm, "data OFDM symbols")

def channel (ppm) :
    rx = add_echo(packet, 96, 0.4)
    rx = np.concatenate([np.zeros(3000), rx, np.zeros(3000)])
    rx = add_clock_offset(rx, ppm)
    return add_awgn(rx, 25)

def decode (received, track) :
    start, peak, strength, corr = find_packet(received)
    rx, H, slopes = receive(received[start:], len(symbols), track)
    errors = np.sum(symbols_to_bits(rx) != bits)
    return rx, slopes, errors, start

print()
print(" ppm   errors without tracking   errors with tracking")
for ppm in [0, 20, 50, 100, 200] :
    received = channel(ppm)
    e_off = decode(received, False)[2]
    e_on = decode(received, True)[2]
    print(f"{ppm:4d}   {e_off:22d}   {e_on:20d}   (of {len(bits)})")

received = channel(50)
rx_off, s_off, e_off, start = decode(received, False)
rx_on, s_on, e_on, start = decode(received, True)

L = N + NCP
H = estimate_channel(received[start : start + L])
plt.figure(figsize=(8, 4))
for m in [1, 20, 40, 60] :
    Y = block_to_bins(received[start + m * L : start + (m + 1) * L])
    plt.plot(PILOT_BINS, pilot_phases(Y, H), 'o-', label=f"OFDM symbol {m}")
plt.xlabel("bin k")
plt.ylabel("pilot phase error (rad)")
plt.title("50 ppm: phase grows with bin k AND with symbol number")
plt.legend()
plt.grid(True)
plt.show()

plt.figure(figsize=(8, 3))
plt.plot(np.arange(1, len(s_on) + 1), s_on, 'o-')
plt.xlabel("OFDM symbol")
plt.ylabel("fitted slope (rad per bin)")
plt.title("Estimated drift: slope grows linearly over the packet")
plt.grid(True)
plt.show()

fig, ax = plt.subplots(1, 2, figsize=(10, 5))
for axis, s, t in [(ax[0], rx_off, f"50 ppm, no tracking: {e_off} errors"), (ax[1], rx_on, f"50 ppm, with tracking: {e_on} errors")] :
    axis.scatter(s.real, s.imag, s=4, alpha=0.5, c='green')
    axis.axhline(0, color='black', linewidth=0.5)
    axis.axvline(0, color='black', linewidth=0.5)
    axis.set_title(t)
    axis.set_aspect('equal')
    axis.grid(True)
plt.show()