#include "modem.hpp"
#include <iostream>

using namespace modem;

int main(int argc, char** argv) {
    if (argc < 3) {
        std::cout << "usage: modem_tx \"message\" output.wav\n";
        return 1;
    }
    std::string message = argv[1];
    std::string path = argv[2];

    std::vector<double> packet = build_packet(message);
    std::vector<double> audio(FS / 2, 0.0);
    audio.insert(audio.end(), packet.begin(), packet.end());
    audio.insert(audio.end(), FS / 2, 0.0);

    write_wav(path, audio, FS);
    std::cout << "wrote " << path << ": " << (double)audio.size() / FS << " s, "
              << message.size() << " bytes\n";
    return 0;
}
