#include "modem.hpp"
#include <algorithm>
#include <cmath>

namespace modem {

std::vector<double> deinterleave(const std::vector<double>& values) {
    std::vector<int> order = permutation(values.size(), 321);
    std::vector<double> out(values.size());
    for (size_t i = 0; i < values.size(); i++) out[order[i]] = values[i];
    return out;
}

bool read_header(const std::vector<double>& soft, int& n_bytes) {
    std::vector<double> combined(32, 0.0);
    for (int r = 0; r < HEADER_REPEAT; r++)
        for (int i = 0; i < 32; i++) combined[i] += soft[r * 32 + i];

    std::vector<int> bits(32);
    for (int i = 0; i < 32; i++) bits[i] = combined[i] < 0 ? 1 : 0;

    n_bytes = bits_to_int(bits, 0, 16);
    std::vector<uint8_t> length_bytes = {(uint8_t)(n_bytes >> 8), (uint8_t)(n_bytes & 255)};
    return (crc32(length_bytes) & 0xFFFF) == bits_to_int(bits, 16, 16);
}

bool check_crc(const std::vector<int>& bits, std::vector<int>& payload) {
    payload.assign(bits.begin(), bits.end() - 32);
    return crc32(bits_to_bytes(payload)) == bits_to_int(bits, bits.size() - 32, 32);
}

DecodeResult decode_packet(const std::vector<double>& received) {
    DecodeResult result;
    SyncResult sync = find_packet(received);
    result.strength = sync.strength;
    result.peak = sync.peak;
    result.quality = sync.quality;

    const int header_len = 32 * HEADER_REPEAT;
    RxResult header = receive(received, sync.start, header_len / 2, false);
    std::vector<double> header_soft = soft_bits(header.symbols, header.H);
    result.header_ok = read_header(header_soft, result.n_bytes);
    if (!result.header_ok) return result;

    int n_coded = 2 * (8 * result.n_bytes + 32 + 6);
    int n_data = data_bins().size();
    int n_ofdm = ((header_len + n_coded) / 2 + n_data - 1) / n_data;
    result.end = sync.start + BACKOFF + (1 + n_ofdm) * (N + NCP);
    RxResult full = receive(received, sync.start, (header_len + n_coded) / 2, true);
    std::vector<double> soft = soft_bits(full.symbols, full.H);

    const double a = 1.0 / std::sqrt(2.0);
    double error = 0;
    int n_points = full.symbols.size() - header_len / 2;
    int stride = std::max(1, n_points / 600);
    for (int i = header_len / 2; i < (int)full.symbols.size(); i++) {
        cpx x = full.symbols[i];
        cpx ideal(x.real() >= 0 ? a : -a, x.imag() >= 0 ? a : -a);
        error += std::norm(x - ideal);
        if ((i - header_len / 2) % stride == 0) {
            result.constellation.push_back(x.real());
            result.constellation.push_back(x.imag());
        }
    }
    result.snr_db = 10 * std::log10(n_points / (error + 1e-12));
    std::vector<double> coded(soft.begin() + header_len, soft.begin() + header_len + n_coded);
    result.coded_soft = deinterleave(coded);

    std::vector<int> bits = scramble(viterbi_decode(result.coded_soft));
    std::vector<int> payload;
    result.crc_ok = check_crc(bits, payload);
    result.text = bits_to_text(payload);
    return result;
}

std::vector<double> resample(const std::vector<double>& x, int fs_in, int fs_out) {
    if (fs_in == fs_out) return x;
    const int taps = 32;
    double ratio = (double)fs_out / fs_in;
    double cutoff = 0.95 * std::min(1.0, ratio);
    int n_out = (int)(x.size() * ratio);
    std::vector<double> y(n_out, 0.0);

    for (int i = 0; i < n_out; i++) {
        double t = i / ratio;
        int center = (int)std::floor(t);
        double sum = 0.0;
        for (int j = center - taps + 1; j <= center + taps; j++) {
            if (j < 0 || j >= (int)x.size()) continue;
            double d = t - j;
            double arg = M_PI * cutoff * d;
            double sinc = std::abs(arg) < 1e-12 ? 1.0 : std::sin(arg) / arg;
            double window = 0.5 + 0.5 * std::cos(M_PI * d / taps);
            sum += x[j] * cutoff * sinc * window;
        }
        y[i] = sum;
    }
    return y;
}

}
