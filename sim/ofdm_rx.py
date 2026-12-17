import numpy as np
from params import N, NCP, USED_BINS, DATA_BINS, PILOT_BINS, PILOT_VALUES, TRAIN_VALUES

def block_to_bins (block) :
    x = block[NCP:]
    return np.fft.fft(x)

def estimate_channel (train_block) :
    Y = block_to_bins(train_block)
    H = np.zeros(N, dtype=complex)
    for i in range(len(USED_BINS)) :
        k = USED_BINS[i]
        H[k] = Y[k] / TRAIN_VALUES[i]
    return H

def pilot_phases (Y, H) :
    phases = []
    for i in range(len(PILOT_BINS)) :
        k = PILOT_BINS[i]
        phases.append(np.angle(Y[k] / H[k] / PILOT_VALUES[i]))
    return np.unwrap(np.array(phases))

def read_ofdm_symbol (block, H, track=True) :
    Y = block_to_bins(block)

    slope, offset = 0.0, 0.0
    if track :
        phases = pilot_phases(Y, H)
        slope, offset = np.polyfit(PILOT_BINS, phases, 1)

    data = []
    for k in DATA_BINS :
        correction = np.exp(-1j * (slope * k + offset))
        data.append(Y[k] / H[k] * correction)
    return np.array(data), slope

def receive (signal, n_symbols, track=True) :
    L = N + NCP
    n_blocks = len(signal) // L

    H = estimate_channel(signal[0 : L])

    symbols = []
    slopes = []
    for m in range(1, n_blocks) :
        block = signal[m * L : (m + 1) * L]
        data, slope = read_ofdm_symbol(block, H, track)
        symbols.append(data)
        slopes.append(slope)

    symbols = np.concatenate(symbols)
    return symbols[:n_symbols], H, slopes