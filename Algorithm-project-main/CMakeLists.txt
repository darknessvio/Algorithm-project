cmake_minimum_required(VERSION 3.16)
project(BookSearch LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)

add_executable(cli main_cli.cpp)
add_executable(tests main_tests.cpp)

foreach(target cli tests)
    target_compile_options(${target} PRIVATE -O2 -Wall -Wextra -Wpedantic)
    target_include_directories(${target} PRIVATE "${CMAKE_CURRENT_SOURCE_DIR}")
endforeach()

enable_testing()
add_test(NAME book_search_tests COMMAND tests)
