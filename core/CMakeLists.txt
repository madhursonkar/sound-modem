cmake_minimum_required(VERSION 3.16)
project(sound_modem CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
if(NOT CMAKE_BUILD_TYPE)
    set(CMAKE_BUILD_TYPE Release)
endif()

add_library(modem
    src/prng.cpp
    src/qpsk.cpp
    src/fft.cpp
    src/framing.cpp
    src/fec.cpp
    src/tx.cpp
    src/wav.cpp
    src/rx.cpp
    src/decode.cpp
)
target_include_directories(modem PUBLIC include)

enable_testing()
add_executable(test_part1 tests/test_part1.cpp)
target_link_libraries(test_part1 modem)
target_compile_definitions(test_part1 PRIVATE VECTOR_DIR="${CMAKE_CURRENT_SOURCE_DIR}/tests/vectors/")
add_test(NAME part1 COMMAND test_part1)

add_executable(test_part2 tests/test_part2.cpp)
target_link_libraries(test_part2 modem)
target_compile_definitions(test_part2 PRIVATE VECTOR_DIR="${CMAKE_CURRENT_SOURCE_DIR}/tests/vectors/")
add_test(NAME part2 COMMAND test_part2)

add_executable(modem_tx tools/modem_tx.cpp)
target_link_libraries(modem_tx modem)

add_executable(test_part3 tests/test_part3.cpp)
target_link_libraries(test_part3 modem)
target_compile_definitions(test_part3 PRIVATE VECTOR_DIR="${CMAKE_CURRENT_SOURCE_DIR}/tests/vectors/")
add_test(NAME part3 COMMAND test_part3)

add_executable(test_part4 tests/test_part4.cpp)
target_link_libraries(test_part4 modem)
target_compile_definitions(test_part4 PRIVATE VECTOR_DIR="${CMAKE_CURRENT_SOURCE_DIR}/tests/vectors/")
add_test(NAME part4 COMMAND test_part4)

add_executable(modem_rx tools/modem_rx.cpp)
target_link_libraries(modem_rx modem)
