#include "modem.hpp"
#include <cmath>
#include <fstream>
#include <stdexcept>

namespace modem {

void write_u32(std::ofstream& f, uint32_t v) { f.write((const char*)&v, 4); }
void write_u16(std::ofstream& f, uint16_t v) { f.write((const char*)&v, 2); }

void write_wav(const std::string& path, const std::vector<double>& samples, int fs) {
    std::ofstream f(path, std::ios::binary);
    uint32_t data_bytes = samples.size() * 2;

    f.write("RIFF", 4);
    write_u32(f, 36 + data_bytes);
    f.write("WAVE", 4);
    f.write("fmt ", 4);
    write_u32(f, 16);
    write_u16(f, 1);
    write_u16(f, 1);
    write_u32(f, fs);
    write_u32(f, fs * 2);
    write_u16(f, 2);
    write_u16(f, 16);
    f.write("data", 4);
    write_u32(f, data_bytes);

    for (double x : samples) {
        double v = std::round(x * 32767.0);
        if (v > 32767) v = 32767;
        if (v < -32768) v = -32768;
        int16_t s = (int16_t)v;
        f.write((const char*)&s, 2);
    }
}

std::vector<double> read_wav(const std::string& path, int& fs) {
    std::ifstream f(path, std::ios::binary);
    if (!f) throw std::runtime_error("cannot open " + path);

    char id[4];
    uint32_t size;
    f.read(id, 4);
    f.read((char*)&size, 4);
    f.read(id, 4);

    uint16_t format = 0, channels = 0, bits = 0;
    std::vector<double> samples;
    while (f.read(id, 4)) {
        f.read((char*)&size, 4);
        std::string chunk(id, 4);
        if (chunk == "fmt ") {
            std::vector<char> buf(size);
            f.read(buf.data(), size);
            format = *(uint16_t*)&buf[0];
            channels = *(uint16_t*)&buf[2];
            fs = *(uint32_t*)&buf[4];
            bits = *(uint16_t*)&buf[14];
        } else if (chunk == "data") {
            if (format != 1 || bits != 16) throw std::runtime_error("only 16-bit PCM WAV is supported");
            int frames = size / (2 * channels);
            for (int i = 0; i < frames; i++) {
                int16_t s;
                f.read((char*)&s, 2);
                samples.push_back(s / 32768.0);
                f.seekg(2 * (channels - 1), std::ios::cur);
            }
            break;
        } else {
            f.seekg(size + (size & 1), std::ios::cur);
        }
    }
    return samples;
}

}
