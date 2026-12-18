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
)
target_include_directories(modem PUBLIC include)

enable_testing()
add_executable(test_part1 tests/test_part1.cpp)
target_link_libraries(test_part1 modem)
target_compile_definitions(test_part1 PRIVATE VECTOR_DIR="${CMAKE_CURRENT_SOURCE_DIR}/tests/vectors/")
add_test(NAME part1 COMMAND test_part1)
