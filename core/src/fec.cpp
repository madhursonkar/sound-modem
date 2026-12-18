#include "modem.hpp"

namespace modem {

const int G1 = 0133;
const int G2 = 0171;
const int K = 7;

int parity(int x) {
    return __builtin_popcount(x) % 2;
}

std::vector<int> conv_encode(const std::vector<int>& bits) {
    std::vector<int> input = bits;
    for (int i = 0; i < K - 1; i++) input.push_back(0);

    std::vector<int> out;
    int state = 0;
    for (int b : input) {
        int reg = (b << (K - 1)) | state;
        out.push_back(parity(reg & G1));
        out.push_back(parity(reg & G2));
        state = reg >> 1;
    }
    return out;
}

std::vector<int> viterbi_decode(const std::vector<double>& soft) {
    const int n_states = 1 << (K - 1);
    int n_steps = soft.size() / 2;

    std::vector<std::vector<int>> next_state(n_states, std::vector<int>(2));
    std::vector<std::vector<std::vector<int>>> outputs(n_states, std::vector<std::vector<int>>(2, std::vector<int>(2)));
    for (int state = 0; state < n_states; state++) {
        for (int b = 0; b < 2; b++) {
            int reg = (b << (K - 1)) | state;
            next_state[state][b] = reg >> 1;
            outputs[state][b][0] = parity(reg & G1);
            outputs[state][b][1] = parity(reg & G2);
        }
    }

    std::vector<double> metric(n_states, -1e18);
    metric[0] = 0;
    std::vector<std::vector<int>> history(n_steps, std::vector<int>(n_states, 0));
    std::vector<std::vector<int>> bit_in(n_steps, std::vector<int>(n_states, 0));

    for (int t = 0; t < n_steps; t++) {
        double s0 = soft[2 * t];
        double s1 = soft[2 * t + 1];
        std::vector<double> new_metric(n_states, -1e18);
        for (int state = 0; state < n_states; state++) {
            if (metric[state] < -1e17) continue;
            for (int b = 0; b < 2; b++) {
                double branch = s0 * (1 - 2 * outputs[state][b][0]) + s1 * (1 - 2 * outputs[state][b][1]);
                int ns = next_state[state][b];
                double m = metric[state] + branch;
                if (m > new_metric[ns]) {
                    new_metric[ns] = m;
                    history[t][ns] = state;
                    bit_in[t][ns] = b;
                }
            }
        }
        metric = new_metric;
    }

    std::vector<int> bits(n_steps);
    int state = 0;
    for (int t = n_steps - 1; t >= 0; t--) {
        bits[t] = bit_in[t][state];
        state = history[t][state];
    }
    bits.resize(n_steps - (K - 1));
    return bits;
}

}
