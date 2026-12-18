#include "modem.hpp"
#include <cmath>

namespace modem {

void fft(std::vector<cpx>& a) {
    int n = a.size();

    for (int i = 1, j = 0; i < n; i++) {
        int bit = n >> 1;
        while (j & bit) {
            j ^= bit;
            bit >>= 1;
        }
        j ^= bit;
        if (i < j) std::swap(a[i], a[j]);
    }

    for (int len = 2; len <= n; len <<= 1) {
        double angle = -2.0 * M_PI / len;
        cpx w_step(std::cos(angle), std::sin(angle));
        for (int start = 0; start < n; start += len) {
            cpx w(1.0, 0.0);
            for (int k = 0; k < len / 2; k++) {
                cpx even = a[start + k];
                cpx odd = a[start + k + len / 2] * w;
                a[start + k] = even + odd;
                a[start + k + len / 2] = even - odd;
                w *= w_step;
            }
        }
    }
}

void ifft(std::vector<cpx>& a) {
    for (cpx& x : a) x = std::conj(x);
    fft(a);
    double n = a.size();
    for (cpx& x : a) x = std::conj(x) / n;
}

}
