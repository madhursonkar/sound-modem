import numpy as np
from qpsk import bits_to_symbol
from ofdm_tx import transmit_packet
from ofdm_rx import receive
from sync import find_packet
from fec import conv_encode, viterbi_decode
from framing import text_to_bits, bits_to_text, add_crc, check_crc, scramble, interleave, deinterleave, make_header, read_header
from params import DATA_BINS

def build_packet (text) :
    payload = text_to_bits(text)
    n_bytes = len(payload) // 8

    bits = add_crc(payload)
    bits = scramble(bits)
    coded = conv_encode(bits)
    coded = interleave(coded)

    header = make_header(n_bytes)
    symbols = bits_to_symbol(np.concatenate([header, coded]))
    return transmit_packet(symbols)

def soft_bits (symbols, H) :
    soft = []
    for i in range(len(symbols)) :
        k = DATA_BINS[i % len(DATA_BINS)]
        weight = np.abs(H[k]) ** 2
        soft.append(symbols[i].imag * weight)
        soft.append(symbols[i].real * weight)
    return np.array(soft)

def decode_packet (received) :
    start, peak, strength, corr = find_packet(received)
    signal = received[start:]

    header_len = 32 * 7
    symbols, H, slopes = receive(signal, header_len // 2, track=False)
    n_bytes, header_ok = read_header(soft_bits(symbols, H))
    if not header_ok :
        return None, {"header_ok": False, "strength": strength, "peak": peak, "corr": corr}

    n_coded = 2 * (8 * n_bytes + 32 + 6)
    symbols, H, slopes = receive(signal, (header_len + n_coded) // 2)
    soft = soft_bits(symbols, H)
    coded_soft = soft[header_len : header_len + n_coded]
    coded_soft = deinterleave(coded_soft)

    bits = viterbi_decode(coded_soft)
    bits = scramble(bits)
    crc_ok, payload = check_crc(bits)

    info = {"header_ok": True, "crc_ok": crc_ok, "n_bytes": n_bytes, "coded_soft": coded_soft,
            "symbols": symbols[header_len // 2 :], "H": H, "strength": strength, "peak": peak, "corr": corr}
    return bits_to_text(payload), info