import numpy as np
from scipy.signal import correlate
from params import FS, CHIRP_LEN, CHIRP_F0, CHIRP_F1, GAP, BACKOFF

def make_chirp () :
    t = np.arange(CHIRP_LEN) / FS
    T = CHIRP_LEN / FS
    phase = 2 * np.pi * (CHIRP_F0 * t + (CHIRP_F1 - CHIRP_F0) / (2 * T) * t ** 2)
    chirp = np.sin(phase)
    fade = 240
    window = np.ones(CHIRP_LEN)
    window[:fade] = np.linspace(0, 1, fade)
    window[-fade:] = np.linspace(1, 0, fade)
    return chirp * window

def find_packet (received) :
    chirp = make_chirp()
    corr = correlate(received, chirp, mode='valid', method='fft')
    peak = np.argmax(np.abs(corr))
    strength = np.abs(corr[peak]) / np.median(np.abs(corr))
    start = peak + CHIRP_LEN + GAP - BACKOFF
    return start, peak, strength, corr