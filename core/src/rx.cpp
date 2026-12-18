#include "modem.hpp"
#include <algorithm>
#include <cmath>

namespace modem {

double median(std::vector<double> v) {
    size_t n = v.size();
    std::nth_element(v.begin(), v.begin() + n / 2, v.end());
    double upper = v[n / 2];
    if (n % 2 == 1) return upper;
    double lower = *std::max_element(v.begin(), v.begin() + n / 2);
    return (lower + upper) / 2.0;
}

SyncResult find_packet(const std::vector<double>& received) {
    std::vector<double> chirp = make_chirp();
    int n_valid = (int)received.size() - CHIRP_LEN + 1;

    int size = 1;
    while (size < (int)received.size() + CHIRP_LEN) size <<= 1;

    std::vector<cpx> A(size, 0.0), B(size, 0.0);
    for (size_t i = 0; i < received.size(); i++) A[i] = received[i];
    for (int i = 0; i < CHIRP_LEN; i++) B[i] = chirp[i];
    fft(A);
    fft(B);
    for (int i = 0; i < size; i++) A[i] *= std::conj(B[i]);
    ifft(A);

    std::vector<double> corr(n_valid);
    for (int i = 0; i < n_valid; i++) corr[i] = std::abs(A[i].real());

    int peak = std::max_element(corr.begin(), corr.end()) - corr.begin();
    double strength = corr[peak] / median(corr);
    int start = peak + CHIRP_LEN + GAP - BACKOFF;

    double chirp_energy = 0, segment_energy = 0;
    for (int i = 0; i < CHIRP_LEN; i++) {
        chirp_energy += chirp[i] * chirp[i];
        segment_energy += received[peak + i] * received[peak + i];
    }
    double quality = corr[peak] / std::sqrt(chirp_energy * segment_energy + 1e-30);
    return {start, peak, strength, quality};
}

std::vector<cpx> block_to_bins(const std::vector<double>& signal, int pos) {
    std::vector<cpx> x(N, 0.0);
    for (int i = 0; i < N; i++) {
        int idx = pos + NCP + i;
        if (idx >= 0 && idx < (int)signal.size()) x[i] = signal[idx];
    }
    fft(x);
    return x;
}

std::vector<cpx> estimate_channel(const std::vector<double>& signal, int pos) {
    std::vector<cpx> Y = block_to_bins(signal, pos);
    std::vector<cpx> H(N, 0.0);
    std::vector<int> bins = used_bins();
    std::vector<cpx> values = train_values();
    for (size_t i = 0; i < bins.size(); i++) H[bins[i]] = Y[bins[i]] / values[i];
    return H;
}

std::vector<cpx> pilot_ratios(const std::vector<cpx>& Y, const std::vector<cpx>& H) {
    std::vector<int> bins = pilot_bins();
    std::vector<cpx> values = pilot_values();
    std::vector<cpx> z(bins.size());
    for (size_t i = 0; i < bins.size(); i++) z[i] = Y[bins[i]] * std::conj(H[bins[i]]) / values[i];
    return z;
}

double estimate_slope(const std::vector<cpx>& Y, const std::vector<cpx>& H) {
    std::vector<cpx> z = pilot_ratios(Y, H);
    cpx sum = 0.0;
    for (size_t i = 1; i < z.size(); i++) sum += z[i] * std::conj(z[i - 1]);
    return std::arg(sum) / PILOT_SPACING;
}

RxResult receive(const std::vector<double>& signal, int start, int n_symbols, bool track) {
    const int L = N + NCP;
    std::vector<int> dbins = data_bins();
    std::vector<int> pbins = pilot_bins();
    int n_data = dbins.size();
    int n_blocks = 1 + (n_symbols + n_data - 1) / n_data;

    RxResult result;
    result.H = estimate_channel(signal, start);

    std::vector<std::vector<cpx>> all_Y;
    for (int m = 1; m < n_blocks; m++) {
        all_Y.push_back(block_to_bins(signal, start + m * L));
        result.slopes.push_back(estimate_slope(all_Y.back(), result.H));
    }

    std::vector<double> slopes(all_Y.size(), 0.0);
    if (track) {
        double num = 0, den = 0;
        for (size_t i = 0; i < all_Y.size(); i++) {
            double m = i + 1;
            num += m * result.slopes[i];
            den += m * m;
        }
        double rate = num / den;
        for (size_t i = 0; i < all_Y.size(); i++) slopes[i] = rate * (i + 1);
    }

    for (size_t i = 0; i < all_Y.size(); i++) {
        const std::vector<cpx>& Y = all_Y[i];
        double offset = 0.0;
        if (track) {
            std::vector<cpx> z = pilot_ratios(Y, result.H);
            cpx sum = 0.0;
            for (size_t p = 0; p < z.size(); p++) sum += z[p] * std::polar(1.0, -slopes[i] * pbins[p]);
            offset = std::arg(sum);
        }
        for (int k : dbins) {
            cpx correction = std::polar(1.0, -(slopes[i] * k + offset));
            result.symbols.push_back(Y[k] / result.H[k] * correction);
        }
    }

    result.symbols.resize(n_symbols);
    return result;
}

std::vector<double> soft_bits(const std::vector<cpx>& symbols, const std::vector<cpx>& H) {
    std::vector<int> dbins = data_bins();
    std::vector<double> soft;
    for (size_t i = 0; i < symbols.size(); i++) {
        int k = dbins[i % dbins.size()];
        double weight = std::norm(H[k]);
        soft.push_back(symbols[i].imag() * weight);
        soft.push_back(symbols[i].real() * weight);
    }
    return soft;
}

}
