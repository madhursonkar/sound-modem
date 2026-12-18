#include "modem.hpp"
#include <algorithm>
#include <cmath>

namespace modem {

std::vector<double> make_chirp() {
    const int fade = 240;
    double T = (double)CHIRP_LEN / FS;
    std::vector<double> chirp(CHIRP_LEN);
    for (int i = 0; i < CHIRP_LEN; i++) {
        double t = (double)i / FS;
        double phase = 2 * M_PI * (CHIRP_F0 * t + (CHIRP_F1 - CHIRP_F0) / (2 * T) * t * t);
        double window = 1.0;
        if (i < fade) window = (double)i / (fade - 1);
        if (i >= CHIRP_LEN - fade) window = 1.0 - (double)(i - (CHIRP_LEN - fade)) / (fade - 1);
        chirp[i] = std::sin(phase) * window;
    }
    return chirp;
}

std::vector<double> bins_to_samples(std::vector<cpx> X) {
    for (int k = 1; k < N / 2; k++) X[N - k] = std::conj(X[k]);
    ifft(X);

    std::vector<double> out;
    for (int i = N - NCP; i < N; i++) out.push_back(X[i].real());
    for (int i = 0; i < N; i++) out.push_back(X[i].real());
    return out;
}

std::vector<double> make_training_symbol() {
    std::vector<cpx> X(N, 0.0);
    std::vector<int> bins = used_bins();
    std::vector<cpx> values = train_values();
    for (size_t i = 0; i < bins.size(); i++) X[bins[i]] = values[i];
    return bins_to_samples(X);
}

std::vector<double> make_ofdm_symbol(const std::vector<cpx>& data) {
    std::vector<cpx> X(N, 0.0);
    std::vector<int> dbins = data_bins();
    std::vector<int> pbins = pilot_bins();
    std::vector<cpx> pvalues = pilot_values();
    for (size_t i = 0; i < dbins.size(); i++) X[dbins[i]] = data[i];
    for (size_t i = 0; i < pbins.size(); i++) X[pbins[i]] = pvalues[i];
    return bins_to_samples(X);
}

std::vector<double> transmit(const std::vector<cpx>& symbols) {
    int n_data = data_bins().size();
    int n_ofdm = (symbols.size() + n_data - 1) / n_data;

    std::vector<cpx> padded(n_ofdm * n_data, 0.0);
    std::copy(symbols.begin(), symbols.end(), padded.begin());

    std::vector<double> signal = make_training_symbol();
    for (int m = 0; m < n_ofdm; m++) {
        std::vector<cpx> chunk(padded.begin() + m * n_data, padded.begin() + (m + 1) * n_data);
        std::vector<double> s = make_ofdm_symbol(chunk);
        signal.insert(signal.end(), s.begin(), s.end());
    }
    return signal;
}

std::vector<double> transmit_packet(const std::vector<cpx>& symbols) {
    std::vector<double> ofdm = transmit(symbols);

    double peak = 0;
    for (double x : ofdm) peak = std::max(peak, std::abs(x));
    for (double& x : ofdm) x = x / peak * 0.9;

    double mean = 0, var = 0;
    for (double x : ofdm) mean += x;
    mean /= ofdm.size();
    for (double x : ofdm) var += (x - mean) * (x - mean);
    double std_dev = std::sqrt(var / ofdm.size());

    std::vector<double> packet = make_chirp();
    for (double& x : packet) x *= std::sqrt(2.0) * std_dev;
    packet.insert(packet.end(), GAP, 0.0);
    packet.insert(packet.end(), ofdm.begin(), ofdm.end());
    return packet;
}

std::vector<double> build_packet(const std::string& text) {
    std::vector<int> payload = text_to_bits(text);
    int n_bytes = payload.size() / 8;

    std::vector<int> coded = interleave(conv_encode(scramble(add_crc(payload))));
    std::vector<int> bits = make_header(n_bytes);
    bits.insert(bits.end(), coded.begin(), coded.end());

    return transmit_packet(bits_to_symbols(bits));
}

}
