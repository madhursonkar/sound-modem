import numpy as np
import pyroomacoustics as pra
from params import FS

def add_echo (signal, delay, gain) :
    out = np.copy(signal)
    out[delay:] += gain * signal[:len(signal) - delay]
    return out

def add_delay (signal, delay) :
    return np.concatenate([np.zeros(delay), signal])

def add_awgn (signal, snr_db) :
    p_signal = np.mean(signal ** 2)
    p_noise = p_signal / (10 ** (snr_db / 10))
    noise = np.sqrt(p_noise) * np.random.randn(len(signal))
    return signal + noise

def add_room (signal, room_size, src, mic, absorption) :
    room = pra.ShoeBox(room_size, fs=FS, materials=pra.Material(absorption), max_order=10)
    room.add_source(src, signal=signal)
    room.add_microphone(mic)
    room.simulate()
    rir = room.rir[0][0]
    out = room.mic_array.signals[0]
    return out / np.max(np.abs(out)) * 0.5, rir

def add_clock_offset (signal, ppm) :
    from scipy.interpolate import CubicSpline
    n = np.arange(len(signal))
    spline = CubicSpline(n, signal)
    positions = np.arange(0, len(signal) - 1, 1 + ppm * 1e-6)
    return spline(positions)