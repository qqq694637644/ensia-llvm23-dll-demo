cmake_minimum_required(VERSION 3.24)
project(ensia_llvm23_dll_demo LANGUAGES CXX)

if(NOT WIN32)
  message(FATAL_ERROR "This demo targets Windows only.")
endif()

if(NOT CMAKE_SIZEOF_VOID_P EQUAL 4)
  message(FATAL_ERROR "This demo must be configured for 32-bit x86 (CMAKE_SIZEOF_VOID_P=4).")
endif()

set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)

if(NOT ENSIA_PLUGIN AND DEFINED ENV{ENSIA_PLUGIN})
  set(ENSIA_PLUGIN "$ENV{ENSIA_PLUGIN}")
endif()
if(NOT ENSIA_PLUGIN)
  message(FATAL_ERROR "ENSIA_PLUGIN must point to Ensia.dll.")
endif()
if(NOT EXISTS "${ENSIA_PLUGIN}")
  message(FATAL_ERROR "ENSIA_PLUGIN does not exist: ${ENSIA_PLUGIN}")
endif()
file(TO_CMAKE_PATH "${ENSIA_PLUGIN}" ENSIA_PLUGIN)

add_library(demo_baseline SHARED src/demo.cpp)
add_library(demo_obfuscated SHARED src/demo.cpp)
add_executable(selftest tests/selftest.cpp)

target_include_directories(demo_baseline PRIVATE src)
target_include_directories(demo_obfuscated PRIVATE src)
target_link_libraries(demo_baseline PRIVATE user32)
target_link_libraries(demo_obfuscated PRIVATE user32)

foreach(target demo_baseline demo_obfuscated selftest)
  target_compile_options(${target} PRIVATE /EHsc /utf-8 /D_CRT_SECURE_NO_WARNINGS)
endforeach()

target_compile_options(demo_obfuscated PRIVATE
  "/clang:-fpass-plugin=${ENSIA_PLUGIN}"
)
