#include "modem.hpp"

namespace modem {

uint32_t xorshift(uint32_t x) {
    x ^= x << 13;
    x ^= x >> 17;
    x ^= x << 5;
    return x;
}

std::vector<int> prbs(uint32_t seed, int n) {
    std::vector<int> bits(n);
    uint32_t state = seed;
    for (int i = 0; i < n; i++) {
        state = xorshift(state);
        bits[i] = (state >> 31) & 1;
    }
    return bits;
}

std::vector<int> permutation(int n, uint32_t seed) {
    std::vector<int> order(n);
    for (int i = 0; i < n; i++) order[i] = i;
    uint32_t state = seed;
    for (int i = n - 1; i > 0; i--) {
        state = xorshift(state);
        int j = state % (i + 1);
        std::swap(order[i], order[j]);
    }
    return order;
}

}
