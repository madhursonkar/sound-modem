#pragma once
#include <complex>
#include <cstdint>
#include <vector>

using cpx = std::complex<double>;

namespace modem {

const int FS = 48000;
const int N = 4096;
const int NCP = 2048;
const int FIRST_BIN = 172;
const int LAST_BIN = 684;
const int PILOT_SPACING = 32;
const int CHIRP_LEN = 4800;
const double CHIRP_F0 = 2000.0;
const double CHIRP_F1 = 8000.0;
const int GAP = 480;
const int BACKOFF = 64;

uint32_t xorshift(uint32_t x);
std::vector<int> prbs(uint32_t seed, int n);
std::vector<int> permutation(int n, uint32_t seed);

std::vector<cpx> bits_to_symbols(const std::vector<int>& bits);
std::vector<int> symbols_to_bits(const std::vector<cpx>& symbols);

void fft(std::vector<cpx>& a);
void ifft(std::vector<cpx>& a);

std::vector<int> used_bins();
std::vector<int> pilot_bins();
std::vector<int> data_bins();
std::vector<cpx> pilot_values();
std::vector<cpx> train_values();

}
