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

std::vector<double> read_doubles(const std::string& name) {
    std::ifstream f(DIR + name);
    std::vector<double> v;
    double x;
    while (f >> x) v.push_back(x);
    return v;
}

void check(const std::string& name, bool ok, const std::string& detail = "") {
    std::cout << (ok ? "PASS  " : "FAIL  ") << name << " " << detail << "\n";
    if (!ok) failures++;
}

double max_error(const std::vector<double>& a, const std::vector<double>& b) {
    if (a.size() != b.size()) return 1e9;
    double e = 0;
    for (size_t i = 0; i < a.size(); i++) e = std::max(e, std::abs(a[i] - b[i]));
    return e;
}

int main() {
    std::string message = "Hello from the sound modem! This text went through a real room and came out right.";

    std::vector<int> payload = text_to_bits(message);
    check("text to bits", payload == read_ints("tx_payload_bits.txt"));
    check("text round trip", bits_to_text(payload) == message);

    std::vector<int> with_crc = add_crc(payload);
    check("crc32", with_crc == read_ints("tx_crc_bits.txt"));

    std::vector<int> scrambled = scramble(with_crc);
    check("scramble", scrambled == read_ints("tx_scrambled_bits.txt"));
    check("scramble twice = original", scramble(scrambled) == with_crc);

    std::vector<int> coded = conv_encode(scrambled);
    check("convolutional encoder", coded == read_ints("tx_coded_bits.txt"));
    check("interleave", interleave(coded) == read_ints("tx_interleaved_bits.txt"));
    check("header", make_header(payload.size() / 8) == read_ints("tx_header_bits.txt"));

    double e = max_error(make_chirp(), read_doubles("tx_chirp.txt"));
    check("chirp", e < 1e-9, "max error " + std::to_string(e));

    std::vector<double> packet = build_packet(message);
    std::vector<double> expected = read_doubles("tx_packet.txt");
    check("packet length", packet.size() == expected.size(),
          std::to_string(packet.size()) + " vs " + std::to_string(expected.size()));
    e = max_error(packet, expected);
    check("packet samples", e < 1e-9, "max error " + std::to_string(e));

    write_wav("test_out.wav", packet, FS);
    int fs = 0;
    std::vector<double> back = read_wav("test_out.wav", fs);
    e = max_error(back, packet);
    check("wav write and read", fs == FS && e < 1.0 / 16000, "max error " + std::to_string(e));

    std::cout << (failures == 0 ? "\nALL PASSED\n" : "\nSOME TESTS FAILED\n");
    return failures == 0 ? 0 : 1;
}
