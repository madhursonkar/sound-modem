import numpy as np
from params import N, NCP, USED_BINS, DATA_BINS, PILOT_BINS, PILOT_VALUES, TRAIN_VALUES, PILOT_SPACING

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

def pilot_ratios (Y, H) :
    z = []
    for i in range(len(PILOT_BINS)) :
        k = PILOT_BINS[i]
        z.append(Y[k] * np.conj(H[k]) / PILOT_VALUES[i])
    return np.array(z)

def pilot_phases (Y, H) :
    return np.unwrap(np.angle(pilot_ratios(Y, H)))

def estimate_drift (Y, H) :
    z = pilot_ratios(Y, H)
    k = np.array(PILOT_BINS)
    slope = np.angle(np.sum(z[1:] * np.conj(z[:-1]))) / PILOT_SPACING
    offset = np.angle(np.sum(z * np.exp(-1j * slope * k)))
    return slope, offset

def equalise (Y, H, slope, offset) :
    data = []
    for k in DATA_BINS :
        correction = np.exp(-1j * (slope * k + offset))
        data.append(Y[k] / H[k] * correction)
    return np.array(data)

def receive (signal, n_symbols, track=True) :
    L = N + NCP
    n_blocks = 1 + int(np.ceil(n_symbols / len(DATA_BINS)))

    H = estimate_channel(signal[0 : L])

    all_Y = []
    raw_slopes = []
    for m in range(1, n_blocks) :
        Y = block_to_bins(signal[m * L : (m + 1) * L])
        all_Y.append(Y)
        raw_slopes.append(estimate_drift(Y, H)[0])

    m_index = np.arange(1, n_blocks)
    if track :
        rate = np.sum(m_index * np.array(raw_slopes)) / np.sum(m_index ** 2)
        slopes = rate * m_index
    else :
        slopes = np.zeros(len(m_index))

    symbols = []
    for i in range(len(all_Y)) :
        offset = 0.0
        if track :
            z = pilot_ratios(all_Y[i], H) * np.exp(-1j * slopes[i] * np.array(PILOT_BINS))
            offset = np.angle(np.sum(z))
        symbols.append(equalise(all_Y[i], H, slopes[i], offset))

    symbols = np.concatenate(symbols)
    return symbols[:n_symbols], H, list(raw_slopes)