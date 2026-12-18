#include "modem.hpp"
#include <cmath>
#include <fstream>
#include <iostream>
#include <sstream>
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

std::vector<double> read_doubles(const std::string& name) {
    std::ifstream f(DIR + name);
    std::vector<double> v;
    double x;
    while (f >> x) v.push_back(x);
    return v;
}

std::string read_text(const std::string& name) {
    std::ifstream f(DIR + name);
    std::stringstream ss;
    ss << f.rdbuf();
    return ss.str();
}

void check(const std::string& name, bool ok, const std::string& detail = "") {
    std::cout << (ok ? "PASS  " : "FAIL  ") << name << " " << detail << "\n";
    if (!ok) failures++;
}

int main() {
    std::vector<int> out = viterbi_decode(read_doubles("vit_in.txt"));
    check("viterbi vs python", out == read_ints("vit_out.txt"));
    std::vector<int> truth = read_ints("vit_true.txt");
    int errors = 0;
    for (size_t i = 0; i < truth.size(); i++) errors += out[i] != truth[i];
    check("viterbi corrects noisy input", errors == 0, std::to_string(errors) + " errors left");

    std::vector<double> rx = read_doubles("rx_signal.txt");
    std::vector<int> info = read_ints("dec_info.txt");
    DecodeResult r = decode_packet(rx);
    check("header", r.header_ok == (bool)info[0] && r.n_bytes == info[2], "n_bytes " + std::to_string(r.n_bytes));

    std::vector<double> expected = read_doubles("dec_coded_soft.txt");
    double e = 0, scale = 0;
    for (size_t i = 0; i < expected.size(); i++) {
        e = std::max(e, std::abs(r.coded_soft[i] - expected[i]));
        scale = std::max(scale, std::abs(expected[i]));
    }
    check("deinterleaved soft bits", r.coded_soft.size() == expected.size() && e / scale < 1e-6);
    check("viterbi on packet", viterbi_decode(r.coded_soft) == read_ints("dec_viterbi_bits.txt"));
    check("crc", r.crc_ok == (bool)info[1]);
    check("decoded text", r.text == read_text("dec_text.txt"), "\"" + r.text + "\"");

    std::string message = "End to end in C++: modem_tx then modem_rx.";
    std::vector<double> audio(20000, 0.0);
    std::vector<double> packet = build_packet(message);
    audio.insert(audio.end(), packet.begin(), packet.end());
    audio.insert(audio.end(), 20000, 0.0);
    DecodeResult r2 = decode_packet(audio);
    check("C++ tx -> C++ rx", r2.crc_ok && r2.text == message);

    std::vector<double> down = resample(audio, 48000, 44100);
    std::vector<double> up = resample(down, 44100, 48000);
    DecodeResult r3 = decode_packet(up);
    check("through 44.1 kHz and back", r3.crc_ok && r3.text == message);

    std::cout << (failures == 0 ? "\nALL PASSED\n" : "\nSOME TESTS FAILED\n");
    return failures == 0 ? 0 : 1;
}
