import numpy as np
import zlib

HEADER_REPEAT = 7

def text_to_bits (text) :
    data = np.frombuffer(text.encode("utf-8"), dtype=np.uint8)
    return np.unpackbits(data)

def bits_to_text (bits) :
    data = np.packbits(bits.astype(np.uint8)).tobytes()
    return data.decode("utf-8", errors="replace")

def int_to_bits (value, n) :
    return np.array([(value >> (n - 1 - i)) & 1 for i in range(n)])

def bits_to_int (bits) :
    value = 0
    for b in bits :
        value = (value << 1) | int(b)
    return value

def add_crc (bits) :
    crc = zlib.crc32(np.packbits(bits).tobytes())
    return np.concatenate([bits, int_to_bits(crc, 32)])

def check_crc (bits) :
    payload = bits[:-32]
    crc = zlib.crc32(np.packbits(payload).tobytes())
    return crc == bits_to_int(bits[-32:]), payload

def scramble (bits) :
    sequence = np.random.default_rng(789).integers(0, 2, len(bits))
    return bits ^ sequence

def interleave (bits) :
    order = np.random.default_rng(321).permutation(len(bits))
    return bits[order]

def deinterleave (values) :
    order = np.random.default_rng(321).permutation(len(values))
    out = np.zeros(len(values))
    out[order] = values
    return out

def make_header (n_bytes) :
    length_bits = int_to_bits(n_bytes, 16)
    check_bits = int_to_bits(zlib.crc32(bytes([n_bytes >> 8, n_bytes & 255])) & 0xFFFF, 16)
    header = np.concatenate([length_bits, check_bits])
    return np.tile(header, HEADER_REPEAT)

def read_header (soft) :
    combined = soft.reshape(HEADER_REPEAT, 32).sum(axis=0)
    bits = (combined < 0).astype(int)
    n_bytes = bits_to_int(bits[:16])
    expected = zlib.crc32(bytes([n_bytes >> 8, n_bytes & 255])) & 0xFFFF
    return n_bytes, expected == bits_to_int(bits[16:])