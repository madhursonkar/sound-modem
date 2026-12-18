import numpy as np
from qpsk import bits_to_symbol
from prng import prbs

FS = 48000
N = 4096
NCP = 2048

FIRST_BIN = 172
LAST_BIN = 684
PILOT_SPACING = 32

USED_BINS = list(range(FIRST_BIN, LAST_BIN + 1))
PILOT_BINS = USED_BINS[::PILOT_SPACING]
DATA_BINS = [k for k in USED_BINS if k not in PILOT_BINS]

pilot_bits = prbs(123, 2 * len(PILOT_BINS))
PILOT_VALUES = bits_to_symbol(pilot_bits)

train_bits = prbs(456, 2 * len(USED_BINS))
TRAIN_VALUES = bits_to_symbol(train_bits)

CHIRP_LEN = 4800
CHIRP_F0 = 2000
CHIRP_F1 = 8000
GAP = 480
BACKOFF = 64
