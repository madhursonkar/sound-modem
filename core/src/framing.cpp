#include "modem.hpp"

namespace modem {

std::vector<int> text_to_bits(const std::string& text) {
    std::vector<int> bits;
    for (unsigned char c : text)
        for (int i = 7; i >= 0; i--) bits.push_back((c >> i) & 1);
    return bits;
}

std::string bits_to_text(const std::vector<int>& bits) {
    std::string text;
    for (size_t i = 0; i + 7 < bits.size(); i += 8) {
        unsigned char c = 0;
        for (int j = 0; j < 8; j++) c = (c << 1) | bits[i + j];
        text.push_back(c);
    }
    return text;
}

std::vector<int> int_to_bits(uint32_t value, int n) {
    std::vector<int> bits(n);
    for (int i = 0; i < n; i++) bits[i] = (value >> (n - 1 - i)) & 1;
    return bits;
}

uint32_t bits_to_int(const std::vector<int>& bits, int start, int n) {
    uint32_t value = 0;
    for (int i = 0; i < n; i++) value = (value << 1) | bits[start + i];
    return value;
}

std::vector<uint8_t> bits_to_bytes(const std::vector<int>& bits) {
    std::vector<uint8_t> bytes((bits.size() + 7) / 8, 0);
    for (size_t i = 0; i < bits.size(); i++)
        if (bits[i]) bytes[i / 8] |= 1 << (7 - i % 8);
    return bytes;
}

uint32_t crc32(const std::vector<uint8_t>& data) {
    uint32_t crc = 0xFFFFFFFF;
    for (uint8_t byte : data) {
        crc ^= byte;
        for (int i = 0; i < 8; i++) {
            if (crc & 1) crc = (crc >> 1) ^ 0xEDB88320;
            else crc >>= 1;
        }
    }
    return crc ^ 0xFFFFFFFF;
}

std::vector<int> add_crc(const std::vector<int>& bits) {
    std::vector<int> out = bits;
    std::vector<int> crc_bits = int_to_bits(crc32(bits_to_bytes(bits)), 32);
    out.insert(out.end(), crc_bits.begin(), crc_bits.end());
    return out;
}

std::vector<int> scramble(const std::vector<int>& bits) {
    std::vector<int> sequence = prbs(789, bits.size());
    std::vector<int> out(bits.size());
    for (size_t i = 0; i < bits.size(); i++) out[i] = bits[i] ^ sequence[i];
    return out;
}

std::vector<int> interleave(const std::vector<int>& bits) {
    std::vector<int> order = permutation(bits.size(), 321);
    std::vector<int> out(bits.size());
    for (size_t i = 0; i < bits.size(); i++) out[i] = bits[order[i]];
    return out;
}

std::vector<int> make_header(int n_bytes) {
    std::vector<uint8_t> length_bytes = {(uint8_t)(n_bytes >> 8), (uint8_t)(n_bytes & 255)};
    std::vector<int> header = int_to_bits(n_bytes, 16);
    std::vector<int> check = int_to_bits(crc32(length_bytes) & 0xFFFF, 16);
    header.insert(header.end(), check.begin(), check.end());

    std::vector<int> out;
    for (int r = 0; r < HEADER_REPEAT; r++) out.insert(out.end(), header.begin(), header.end());
    return out;
}

}
