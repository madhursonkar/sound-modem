#include "modem.hpp"
#include <cmath>
#include <fstream>
#include <iostream>
#include <string>

using namespace modem;

const std::string DIR = VECTOR_DIR;
int failures = 0;

std::vector<int> read_ints(const std::string& name) {
    std::ifstream f(DIR + name);
    std::vector<int> v;
    int x;
    while (f >> x) v.push_back(x);
    return v;
}

std::vector<cpx> read_complex(const std::string& name) {
    std::ifstream f(DIR + name);
    std::vector<cpx> v;
    double re, im;
    while (f >> re >> im) v.push_back(cpx(re, im));
    return v;
}

void check(const std::string& name, bool ok, const std::string& detail = "") {
    std::cout << (ok ? "PASS  " : "FAIL  ") << name << " " << detail << "\n";
    if (!ok) failures++;
}

double max_error(const std::vector<cpx>& a, const std::vector<cpx>& b) {
    if (a.size() != b.size()) return 1e9;
    double e = 0;
    for (size_t i = 0; i < a.size(); i++) e = std::max(e, std::abs(a[i] - b[i]));
    return e;
}

int main() {
    check("prbs", prbs(789, 1000) == read_ints("prbs_789.txt"));
    check("permutation", permutation(1000, 321) == read_ints("perm_321.txt"));

    std::vector<int> bits = read_ints("qpsk_bits.txt");
    std::vector<cpx> symbols = bits_to_symbols(bits);
    double e = max_error(symbols, read_complex("qpsk_symbols.txt"));
    check("qpsk map", e < 1e-12, "max error " + std::to_string(e));
    check("qpsk demap", symbols_to_bits(symbols) == bits);

    check("bin counts", used_bins().size() == 513 && pilot_bins().size() == 17 && data_bins().size() == 496);

    e = max_error(pilot_values(), read_complex("pilot_values.txt"));
    check("pilot values", e < 1e-12, "max error " + std::to_string(e));
    e = max_error(train_values(), read_complex("train_values.txt"));
    check("training values", e < 1e-12, "max error " + std::to_string(e));

    std::vector<cpx> x = read_complex("fft_in.txt");
    std::vector<cpx> a = x;
    fft(a);
    e = max_error(a, read_complex("fft_out.txt"));
    check("fft vs numpy", e < 1e-9, "max error " + std::to_string(e));

    a = x;
    ifft(a);
    e = max_error(a, read_complex("ifft_out.txt"));
    check("ifft vs numpy", e < 1e-12, "max error " + std::to_string(e));

    fft(a);
    e = max_error(a, x);
    check("fft(ifft(x)) == x", e < 1e-12, "max error " + std::to_string(e));

    std::cout << (failures == 0 ? "\nALL PASSED\n" : "\nSOME TESTS FAILED\n");
    return failures == 0 ? 0 : 1;
}
