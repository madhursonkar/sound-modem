#pragma once
#include <complex>
#include <cstdint>
#include <string>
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
const int HEADER_REPEAT = 7;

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

std::vector<int> text_to_bits(const std::string& text);
std::string bits_to_text(const std::vector<int>& bits);
std::vector<int> int_to_bits(uint32_t value, int n);
uint32_t bits_to_int(const std::vector<int>& bits, int start, int n);
uint32_t crc32(const std::vector<uint8_t>& data);
std::vector<uint8_t> bits_to_bytes(const std::vector<int>& bits);
std::vector<int> add_crc(const std::vector<int>& bits);
std::vector<int> scramble(const std::vector<int>& bits);
std::vector<int> interleave(const std::vector<int>& bits);
std::vector<int> make_header(int n_bytes);

std::vector<int> conv_encode(const std::vector<int>& bits);
std::vector<int> viterbi_decode(const std::vector<double>& soft);

std::vector<double> deinterleave(const std::vector<double>& values);
bool read_header(const std::vector<double>& soft, int& n_bytes);
bool check_crc(const std::vector<int>& bits, std::vector<int>& payload);

struct DecodeResult {
    bool header_ok = false;
    bool crc_ok = false;
    int n_bytes = 0;
    double strength = 0;
    int peak = 0;
    int end = 0;
    double quality = 0;
    double snr_db = 0;
    std::vector<float> constellation;
    std::string text;
    std::vector<double> coded_soft;
};

DecodeResult decode_packet(const std::vector<double>& received);
std::vector<double> resample(const std::vector<double>& x, int fs_in, int fs_out);

std::vector<double> make_chirp();
std::vector<double> bins_to_samples(std::vector<cpx> X);
std::vector<double> make_training_symbol();
std::vector<double> make_ofdm_symbol(const std::vector<cpx>& data);
std::vector<double> transmit(const std::vector<cpx>& symbols);
std::vector<double> transmit_packet(const std::vector<cpx>& symbols);
std::vector<double> build_packet(const std::string& text);

struct SyncResult {
    int start;
    int peak;
    double strength;
    double quality;
};

struct RxResult {
    std::vector<cpx> symbols;
    std::vector<cpx> H;
    std::vector<double> slopes;
};

SyncResult find_packet(const std::vector<double>& received);
std::vector<cpx> block_to_bins(const std::vector<double>& signal, int pos);
std::vector<cpx> estimate_channel(const std::vector<double>& signal, int pos);
std::vector<cpx> pilot_ratios(const std::vector<cpx>& Y, const std::vector<cpx>& H);
double estimate_slope(const std::vector<cpx>& Y, const std::vector<cpx>& H);
RxResult receive(const std::vector<double>& signal, int start, int n_symbols, bool track);
std::vector<double> soft_bits(const std::vector<cpx>& symbols, const std::vector<cpx>& H);

void write_wav(const std::string& path, const std::vector<double>& samples, int fs);
std::vector<double> read_wav(const std::string& path, int& fs);

}
