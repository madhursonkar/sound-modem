import numpy as np
from params import N, NCP, DATA_BINS, PILOT_BINS, PILOT_VALUES

def read_ofdm_symbol (block) :
    """ one OFDM symbol (NCP + N samples) -> 112 equalised data symbols """

    x = block[NCP:]

    Y = np.fft.fft(x)

    H_pilots = []
    for i in range(len(PILOT_BINS)) :
        H_pilots.append(Y[PILOT_BINS[i]] / PILOT_VALUES[i])
    H_pilots = np.array(H_pilots)

    H_data = np.interp(DATA_BINS, PILOT_BINS, H_pilots.real) \
           + 1j * np.interp(DATA_BINS, PILOT_BINS, H_pilots.imag)

    data = []
    for i in range(len(DATA_BINS)) :
        data.append(Y[DATA_BINS[i]] / H_data[i])

    return np.array(data), H_pilots

def receive (signal, n_symbols) :
    """ long real signal -> the first n_symbols QPSK symbols """

    L = N + NCP                         
    n_ofdm = len(signal) // L

    symbols = []
    channel = []
    for m in range(n_ofdm) :
        block = signal[m * L : (m + 1) * L]
        data, H = read_ofdm_symbol(block)
        symbols.append(data)
        channel.append(H)

    symbols = np.concatenate(symbols)
    return symbols[:n_symbols], channel       