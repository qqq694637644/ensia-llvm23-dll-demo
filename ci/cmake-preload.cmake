# Official LLVM 23 Windows archives link LLVMSupport against zlib and zstd,
# but do not ship either static library. vcpkg's static zlib is named zs.lib,
# which CMake's FindZLIB does not search by default; the zstd CMake package
# defines zstd::libzstd_static. Load both before LLVMConfig runs.
if(WIN32)
  find_package(zstd CONFIG QUIET)
  find_library(ZLIB_LIBRARY NAMES zs zlib)
  find_path(ZLIB_INCLUDE_DIR NAMES zlib.h)
endif()
