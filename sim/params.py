import numpy as np
import sounddevice as sd
from qpsk import bits_to_symbol

FS = 48000
N = 1024
NCP = 256

FIRST_BIN = 43
LAST_BIN = 171
PILOT_SPACING = 8

USED_BINS = list(range(FIRST_BIN, LAST_BIN + 1))
PILOT_BINS = USED_BINS[::PILOT_SPACING]
DATA_BINS = [k for k in USED_BINS if k not in PILOT_BINS]

pilot_bits = np.random.default_rng(123).integers(0, 2, 2 * len(PILOT_BINS))
PILOT_VALUES = bits_to_symbol(pilot_bits)

train_bits = np.random.default_rng(456).integers(0, 2, 2 * len(USED_BINS))
TRAIN_VALUES = bits_to_symbol(train_bits)

CHIRP_LEN = 4800
CHIRP_F0 = 2000
CHIRP_F1 = 8000
GAP = 480
BACKOFF = 16