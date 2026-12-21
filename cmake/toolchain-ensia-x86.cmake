# Toolchain for the official LLVM/Clang Windows x64 release, targeting 32-bit x86 COFF.
if(NOT DEFINED ENV{LLVM_ROOT} OR "$ENV{LLVM_ROOT}" STREQUAL "")
  message(FATAL_ERROR "LLVM_ROOT environment variable must point to the extracted official LLVM 23.1.7 directory.")
endif()

file(TO_CMAKE_PATH "$ENV{LLVM_ROOT}" _llvm_root)
set(LLVM_ROOT "${_llvm_root}" CACHE INTERNAL "Official LLVM/Clang root")

set(CMAKE_SYSTEM_NAME Windows)
set(CMAKE_SYSTEM_PROCESSOR x86)

set(CMAKE_C_COMPILER "${_llvm_root}/bin/clang-cl.exe")
set(CMAKE_CXX_COMPILER "${_llvm_root}/bin/clang-cl.exe")
set(CMAKE_C_COMPILER_TARGET i686-pc-windows-msvc)
set(CMAKE_CXX_COMPILER_TARGET i686-pc-windows-msvc)

# Keep the target triple explicit as well; clang-cl accepts --target.
set(CMAKE_C_FLAGS_INIT "--target=i686-pc-windows-msvc")
set(CMAKE_CXX_FLAGS_INIT "--target=i686-pc-windows-msvc")

set(CMAKE_MSVC_RUNTIME_LIBRARY "MultiThreaded" CACHE STRING "" FORCE)

set(CMAKE_EXE_LINKER_FLAGS_INIT "/MACHINE:X86")
set(CMAKE_SHARED_LINKER_FLAGS_INIT "/MACHINE:X86")
