import numpy as np
import matplotlib.pyplot as plt

def bits_to_symbol (bits) :
    """ Converts series of bits to series of qpsk symbols. 
    Assumes that length of array - bits is multiple of 2 """

    symbols = []

    for i in range(0, len(bits), 2):
        b0 = bits[i]
        b1 = bits[i+1]

        if b0 == 0 and b1 == 0 :
            symbols.append(1 + 1j)
        elif b0 == 0 and b1 == 1 :
            symbols.append(-1 + 1j)
        elif b0 == 1 and b1 == 1 :
            symbols.append(-1 -1j)
        else :
            symbols.append(1 - 1j)

    symbols = np.array(symbols) / np.sqrt(2)

    return symbols

def symbols_to_bits (symbols) : 
    """ Converts symbols to series of bits """

    bits = []

    for symbol in symbols :
        real = symbol.real
        imag = symbol.imag

        if (real >= 0 and imag >= 0) :
            bits.append([0, 0])
        elif (real < 0 and imag >= 0) :
            bits.append([0, 1])
        elif (real < 0 and imag < 0) :
            bits.append([1, 1])
        else :
            bits.append([1, 0])

    bits = np.array(bits).flatten()

    return bits

def plot_constellation (symbols) :
    plt.figure(figsize=(7, 7), dpi=140)
    plt.title("QPSK Constellation")
    plt.scatter(symbols.real, symbols.imag, marker='o', alpha=0.7, c='green')
    plt.xlabel("Real")
    plt.ylabel("Imag")
    plt.grid(True)
    plt.axhline(0, color='black', linewidth=0.5)
    plt.axvline(0, color='black', linewidth=0.5)
    plt.axis('equal')
    plt.show()

