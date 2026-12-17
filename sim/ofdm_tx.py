import numpy as np
from params import N, NCP, DATA_BINS, PILOT_BINS, PILOT_VALUES

def make_ofdm_symbol (data_symbols) :
    """ 112 QPSK symbols -> one OFDM symbol (NCP + N real samples) """

    X = np.zeros(N, dtype=complex)

    for i in range(len(DATA_BINS)) :
        X[DATA_BINS[i]] = data_symbols[i]
    for i in range(len(PILOT_BINS)) :
        X[PILOT_BINS[i]] = PILOT_VALUES[i]

    for k in range(1, N // 2) :
        X[N - k] = np.conj(X[k])

    x = np.fft.ifft(X).real

    cp = x[N - NCP:]
    return np.concatenate([cp, x])

def transmit (symbols) :
    """ any number of QPSK symbols -> one long real signal """

    n_data = len(DATA_BINS)                              
    n_ofdm = int(np.ceil(len(symbols) / n_data))         

    padded = np.zeros(n_ofdm * n_data, dtype=complex)
    padded[:len(symbols)] = symbols

    signal = []
    for m in range(n_ofdm) :
        chunk = padded[m * n_data : (m + 1) * n_data]
        signal.append(make_ofdm_symbol(chunk))

    return np.concatenate(signal)