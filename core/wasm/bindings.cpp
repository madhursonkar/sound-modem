#include "modem.hpp"
#include <emscripten/bind.h>
#include <emscripten/val.h>

using namespace emscripten;

val encode(std::string text) {
    std::vector<double> packet = modem::build_packet(text);
    std::vector<float> samples(packet.begin(), packet.end());
    val out = val::global("Float32Array").new_(samples.size());
    out.call<void>("set", val(typed_memory_view(samples.size(), samples.data())));
    return out;
}

val decode(val js_samples, int fs) {
    std::vector<double> samples = convertJSArrayToNumberVector<double>(js_samples);
    if (fs != modem::FS) samples = modem::resample(samples, fs, modem::FS);

    modem::DecodeResult r = modem::decode_packet(samples);
    val out = val::object();
    out.set("headerOk", r.header_ok);
    out.set("crcOk", r.crc_ok);
    out.set("text", r.text);
    out.set("strength", r.strength);
    out.set("nBytes", r.n_bytes);
    out.set("peak", r.peak);
    out.set("end", r.end);
    out.set("quality", r.quality);
    out.set("snr", r.snr_db);
    val points = val::global("Float32Array").new_(r.constellation.size());
    points.call<void>("set", val(typed_memory_view(r.constellation.size(), r.constellation.data())));
    out.set("points", points);
    return out;
}

int min_samples() {
    return modem::CHIRP_LEN + modem::GAP + 3 * (modem::N + modem::NCP);
}

int chirp_len() {
    return modem::CHIRP_LEN + modem::GAP;
}

int sample_rate() {
    return modem::FS;
}

EMSCRIPTEN_BINDINGS(modem_module) {
    function("encode", &encode);
    function("decode", &decode);
    function("sampleRate", &sample_rate);
    function("minSamples", &min_samples);
    function("chirpLength", &chirp_len);
}
