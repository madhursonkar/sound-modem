import numpy as np

G1 = 0o133
G2 = 0o171
K = 7
N_STATES = 2 ** (K - 1)

def parity (x) :
    return bin(x).count("1") % 2

def conv_encode (bits) :
    bits = list(bits) + [0] * (K - 1)
    state = 0
    out = []
    for b in bits :
        reg = (b << (K - 1)) | state
        out.append(parity(reg & G1))
        out.append(parity(reg & G2))
        state = reg >> 1
    return np.array(out)

def build_trellis () :
    next_state = np.zeros((N_STATES, 2), dtype=int)
    outputs = np.zeros((N_STATES, 2, 2), dtype=int)
    for state in range(N_STATES) :
        for b in range(2) :
            reg = (b << (K - 1)) | state
            next_state[state, b] = reg >> 1
            outputs[state, b] = [parity(reg & G1), parity(reg & G2)]
    return next_state, outputs

NEXT_STATE, OUTPUTS = build_trellis()

def viterbi_decode (soft) :
    n_steps = len(soft) // 2
    metric = np.full(N_STATES, -1e18)
    metric[0] = 0
    history = np.zeros((n_steps, N_STATES), dtype=int)
    bit_in = np.zeros((n_steps, N_STATES), dtype=int)

    for t in range(n_steps) :
        s0 = soft[2 * t]
        s1 = soft[2 * t + 1]
        new_metric = np.full(N_STATES, -1e18)
        for state in range(N_STATES) :
            if metric[state] < -1e17 :
                continue
            for b in range(2) :
                o = OUTPUTS[state, b]
                branch = s0 * (1 - 2 * o[0]) + s1 * (1 - 2 * o[1])
                ns = NEXT_STATE[state, b]
                m = metric[state] + branch
                if m > new_metric[ns] :
                    new_metric[ns] = m
                    history[t, ns] = state
                    bit_in[t, ns] = b
        metric = new_metric

    state = 0
    bits = []
    for t in range(n_steps - 1, -1, -1) :
        bits.append(bit_in[t, state])
        state = history[t, state]
    bits = bits[::-1]
    return np.array(bits[: n_steps - (K - 1)])