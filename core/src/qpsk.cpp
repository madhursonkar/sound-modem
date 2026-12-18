#include "modem.hpp"
#include <cmath>

namespace modem {

std::vector<cpx> bits_to_symbols(const std::vector<int>& bits) {
    const double s = 1.0 / std::sqrt(2.0);
    std::vector<cpx> symbols;
    for (size_t i = 0; i + 1 < bits.size(); i += 2) {
        int b0 = bits[i];
        int b1 = bits[i + 1];
        if (b0 == 0 && b1 == 0) symbols.push_back(cpx(s, s));
        else if (b0 == 0 && b1 == 1) symbols.push_back(cpx(-s, s));
        else if (b0 == 1 && b1 == 1) symbols.push_back(cpx(-s, -s));
        else symbols.push_back(cpx(s, -s));
    }
    return symbols;
}

std::vector<int> symbols_to_bits(const std::vector<cpx>& symbols) {
    std::vector<int> bits;
    for (const cpx& x : symbols) {
        bool re = x.real() >= 0;
        bool im = x.imag() >= 0;
        if (re && im) { bits.push_back(0); bits.push_back(0); }
        else if (!re && im) { bits.push_back(0); bits.push_back(1); }
        else if (!re && !im) { bits.push_back(1); bits.push_back(1); }
        else { bits.push_back(1); bits.push_back(0); }
    }
    return bits;
}

std::vector<int> used_bins() {
    std::vector<int> bins;
    for (int k = FIRST_BIN; k <= LAST_BIN; k++) bins.push_back(k);
    return bins;
}

std::vector<int> pilot_bins() {
    std::vector<int> bins;
    for (int k = FIRST_BIN; k <= LAST_BIN; k += PILOT_SPACING) bins.push_back(k);
    return bins;
}

std::vector<int> data_bins() {
    std::vector<int> bins;
    for (int k = FIRST_BIN; k <= LAST_BIN; k++)
        if ((k - FIRST_BIN) % PILOT_SPACING != 0) bins.push_back(k);
    return bins;
}

std::vector<cpx> pilot_values() {
    return bits_to_symbols(prbs(123, 2 * pilot_bins().size()));
}

std::vector<cpx> train_values() {
    return bits_to_symbols(prbs(456, 2 * used_bins().size()));
}

}
