import sys
import numpy as np
from decode_wav import load
from sync import find_packet
from ofdm_rx import receive
from qpsk import bits_to_symbol, symbols_to_bits
from fec import conv_encode
from framing import text_to_bits, add_crc, scramble, interleave, make_header
from params import FS, N, NCP, DATA_BINS

message = "Hello from the sound modem! This text went through a real room and came out right."
path = sys.argv[1] if len(sys.argv) > 1 else "recording.wav"

payload = text_to_bits(message)
coded = interleave(conv_encode(scramble(add_crc(payload))))
tx_bits = np.concatenate([make_header(len(payload) // 8), coded])
tx = bits_to_symbol(tx_bits)

audio = load(path)
start, peak, strength, corr = find_packet(audio)
signal = audio[start:]
n_data = len(DATA_BINS)

for track in [False, True] :
    rx, H, slopes = receive(signal, len(tx), track)
    err = rx - tx
    rx_bits = symbols_to_bits(rx)
    print()
    print("drift tracking ON" if track else "drift tracking OFF")
    print(f"   overall raw bit errors: {np.sum(rx_bits != tx_bits)} / {len(tx_bits)} ({100 * np.mean(rx_bits != tx_bits):.1f} %)")
    print("   per OFDM symbol:  SNR (dB)   raw bit errors")
    for m in range(int(np.ceil(len(tx) / n_data))) :
        a, b = m * n_data, min((m + 1) * n_data, len(tx))
        snr = 10 * np.log10(np.mean(np.abs(tx[a:b]) ** 2) / np.mean(np.abs(err[a:b]) ** 2))
        bit_err = np.sum(rx_bits[2 * a : 2 * b] != tx_bits[2 * a : 2 * b])
        print(f"      symbol {m + 1:2d}:      {snr:5.1f}        {bit_err:4d} / {2 * (b - a)}")

    bins = np.array([DATA_BINS[i % n_data] for i in range(len(tx))])
    print("   per frequency band: SNR (dB)")
    for f0 in range(2, 8) :
        sel = (bins * FS / N >= f0 * 1000) & (bins * FS / N < (f0 + 1) * 1000)
        snr = 10 * np.log10(np.mean(np.abs(tx[sel]) ** 2) / np.mean(np.abs(err[sel]) ** 2))
        print(f"      {f0}-{f0 + 1} kHz: {snr:5.1f}")

m_index = np.arange(1, len(slopes) + 1)
rate = np.sum(m_index * np.array(slopes)) / np.sum(m_index ** 2)
ppm = rate * N / (2 * np.pi) / (N + NCP) * 1e6
print()
print(f"estimated clock offset (rough): {ppm:.0f} ppm")
print(f"chirp strength: {strength:.0f}")

noise = audio[: max(1000, peak - 2000)]
packet_part = audio[peak : peak + len(tx) // len(DATA_BINS) * (N + NCP) + 3 * (N + NCP)]
noise_snr = 10 * np.log10(np.mean(packet_part ** 2) / np.mean(noise ** 2))
print(f"signal vs background noise: {noise_snr:.1f} dB")