from qpsk import bits_to_symbol, symbols_to_bits, plot_constellation
from bits_gen import gen_bits
from noise import add_noise
import numpy as np

bits = gen_bits(500)
symbols = bits_to_symbol(bits)
noisy_symbols = add_noise(symbols, sigma=0.1)
plot_constellation(noisy_symbols)
bits_recovered = symbols_to_bits(noisy_symbols)
print(np.array_equal(bits, bits_recovered))