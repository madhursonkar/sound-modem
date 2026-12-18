#include "modem.hpp"
#include <cmath>
#include <fstream>
#include <iostream>
#include <string>

using namespace modem;

const std::string DIR = VECTOR_DIR;
int failures = 0;

std::vector<double> read_doubles(const std::string& name) {
    std::ifstream f(DIR + name);
    std::vector<double> v;
    double x;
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

template <typename T>
double relative_error(const std::vector<T>& a, const std::vector<T>& b) {
    if (a.size() != b.size()) return 1e9;
    double e = 0, scale = 0;
    for (size_t i = 0; i < a.size(); i++) {
        e = std::max(e, (double)std::abs(a[i] - b[i]));
        scale = std::max(scale, (double)std::abs(b[i]));
    }
    return e / scale;
}

int main() {
    std::vector<double> rx = read_doubles("rx_signal.txt");
    std::vector<double> sync = read_doubles("rx_sync.txt");
    int n_symbols = (int)read_doubles("rx_n_symbols.txt")[0];

    SyncResult s = find_packet(rx);
    check("chirp peak", s.peak == (int)sync[1], std::to_string(s.peak) + " vs " + std::to_string((int)sync[1]));
    check("packet start", s.start == (int)sync[0]);
    check("chirp strength", std::abs(s.strength / sync[2] - 1) < 1e-6,
          std::to_string(s.strength) + " vs " + std::to_string(sync[2]));

    for (std::string name : {"notrack", "track"}) {
        RxResult r = receive(rx, s.start, n_symbols, name == "track");

        std::vector<cpx> H_used;
        for (int k : used_bins()) H_used.push_back(r.H[k]);
        double e = relative_error(H_used, read_complex("rx_H_" + name + ".txt"));
        check("channel estimate (" + name + ")", e < 1e-9, "relative error " + std::to_string(e));

        e = relative_error(r.slopes, read_doubles("rx_slopes_" + name + ".txt"));
        check("drift slopes (" + name + ")", e < 1e-6, "relative error " + std::to_string(e));

        e = relative_error(r.symbols, read_complex("rx_symbols_" + name + ".txt"));
        check("equalised symbols (" + name + ")", e < 1e-6, "relative error " + std::to_string(e));

        e = relative_error(soft_bits(r.symbols, r.H), read_doubles("rx_soft_" + name + ".txt"));
        check("soft bits (" + name + ")", e < 1e-6, "relative error " + std::to_string(e));
    }

    std::cout << (failures == 0 ? "\nALL PASSED\n" : "\nSOME TESTS FAILED\n");
    return failures == 0 ? 0 : 1;
}
