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

}
