import numpy as np
from params import N, NCP, USED_BINS, DATA_BINS, PILOT_BINS, PILOT_VALUES, TRAIN_VALUES, GAP
from sync import make_chirp

def bins_to_samples (X) :
    for k in range(1, N // 2) :
        X[N - k] = np.conj(X[k])

    x = np.fft.ifft(X).real

    cp = x[N - NCP:]
    return np.concatenate([cp, x])

def make_training_symbol () :
    X = np.zeros(N, dtype=complex)
    for i in range(len(USED_BINS)) :
        X[USED_BINS[i]] = TRAIN_VALUES[i]
    return bins_to_samples(X)

def make_ofdm_symbol (data_symbols) :
    X = np.zeros(N, dtype=complex)
    for i in range(len(DATA_BINS)) :
        X[DATA_BINS[i]] = data_symbols[i]
    for i in range(len(PILOT_BINS)) :
        X[PILOT_BINS[i]] = PILOT_VALUES[i]
    return bins_to_samples(X)

def transmit (symbols) :
    n_data = len(DATA_BINS)
    n_ofdm = int(np.ceil(len(symbols) / n_data))

    padded = np.zeros(n_ofdm * n_data, dtype=complex)
    padded[:len(symbols)] = symbols

    signal = [make_training_symbol()]
    for m in range(n_ofdm) :
        chunk = padded[m * n_data : (m + 1) * n_data]
        signal.append(make_ofdm_symbol(chunk))

    return np.concatenate(signal)

def transmit_packet (symbols) :
    ofdm = transmit(symbols)
    ofdm = ofdm / np.max(np.abs(ofdm)) * 0.9
    chirp = make_chirp() * np.sqrt(2) * np.std(ofdm)
    gap = np.zeros(GAP)
    return np.concatenate([chirp, gap, ofdm])