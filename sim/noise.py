import numpy as np

def add_noise(symbols, sigma) :
    rng = np.random.default_rng()
    noise = sigma*(rng.normal(size=symbols.shape) + 1j*rng.normal(size = symbols.shape))
    return symbols + noise