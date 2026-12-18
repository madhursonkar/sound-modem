#include "modem.hpp"
#include <algorithm>
#include <cmath>
#include <iostream>

using namespace modem;

int main(int argc, char** argv) {
    if (argc < 2) {
        std::cout << "usage: modem_rx recording.wav\n";
        return 1;
    }

    int fs = 0;
    std::vector<double> audio;
    try {
        audio = read_wav(argv[1], fs);
    } catch (const std::exception& e) {
        std::cout << "error: " << e.what() << "\n";
        return 1;
    }
    if (fs != FS) {
        std::cout << "resampled from " << fs << " Hz to " << FS << " Hz\n";
        audio = resample(audio, fs, FS);
    }

    double peak = 0;
    for (double x : audio) peak = std::max(peak, std::abs(x));
    std::cout << "peak level: " << peak << "\n";
    if (peak < 1e-3) {
        std::cout << "RESULT: recording is silent\n";
        return 2;
    }

    DecodeResult r = decode_packet(audio);
    std::cout << "chirp strength: " << r.strength << "\n";
    if (!r.header_ok) {
        std::cout << "RESULT: header could not be read\n";
        return 3;
    }
    std::cout << "RESULT: " << (r.crc_ok ? "CRC OK" : "CRC FAILED") << "\n";
    std::cout << "text: " << r.text << "\n";
    return r.crc_ok ? 0 : 4;
}
