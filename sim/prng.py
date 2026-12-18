import numpy as np

def xorshift (x) :
    x ^= (x << 13) & 0xFFFFFFFF
    x ^= x >> 17
    x ^= (x << 5) & 0xFFFFFFFF
    return x

def prbs (seed, n) :
    state = seed
    bits = np.zeros(n, dtype=int)
    for i in range(n) :
        state = xorshift(state)
        bits[i] = (state >> 31) & 1
    return bits

def permutation (n, seed) :
    order = list(range(n))
    state = seed
    for i in range(n - 1, 0, -1) :
        state = xorshift(state)
        j = state % (i + 1)
        order[i], order[j] = order[j], order[i]
    return np.array(order)
