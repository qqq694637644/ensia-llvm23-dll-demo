#include <windows.h>

#include <cstdint>
#include <cstdio>
#include <cstring>

using ComputeFn = int(__cdecl*)(int, int);
using BannerFn = const char*(__cdecl*)();

static FARPROC find_export(HMODULE module, const char* name) {
  FARPROC proc = GetProcAddress(module, name);
  if (proc) {
    return proc;
  }

  if (std::strcmp(name, "DemoCompute") == 0) {
    return GetProcAddress(module, "_DemoCompute@8");
  }
  if (std::strcmp(name, "DemoBanner") == 0) {
    return GetProcAddress(module, "_DemoBanner@0");
  }
  return nullptr;
}

int main(int argc, char** argv) {
  if (argc != 3) {
    std::printf("usage: selftest.exe <baseline.dll> <obfuscated.dll>\n");
    return 2;
  }

  HMODULE baseline = LoadLibraryA(argv[1]);
  if (!baseline) {
    std::printf("SELFTEST FAIL: LoadLibraryA baseline error=%lu\n", GetLastError());
    return 3;
  }

  HMODULE obfuscated = LoadLibraryA(argv[2]);
  if (!obfuscated) {
    std::printf("SELFTEST FAIL: LoadLibraryA obfuscated error=%lu\n", GetLastError());
    FreeLibrary(baseline);
    return 4;
  }

  auto baseline_compute =
      reinterpret_cast<ComputeFn>(find_export(baseline, "DemoCompute"));
  auto obfuscated_compute =
      reinterpret_cast<ComputeFn>(find_export(obfuscated, "DemoCompute"));
  auto baseline_banner =
      reinterpret_cast<BannerFn>(find_export(baseline, "DemoBanner"));
  auto obfuscated_banner =
      reinterpret_cast<BannerFn>(find_export(obfuscated, "DemoBanner"));

  if (!baseline_compute || !obfuscated_compute || !baseline_banner ||
      !obfuscated_banner) {
    std::printf("SELFTEST FAIL: exported function lookup failed\n");
    FreeLibrary(obfuscated);
    FreeLibrary(baseline);
    return 5;
  }

  const int inputs[][2] = {
      {0, 0},       {1, 2},          {-7, 42},      {123456789, -987654321},
      {-2147483647, -1}, {2147483647, 1}, {0x12345678, 0x0BADF00D},
      {17, 17},
  };

  for (const auto& input : inputs) {
    const int expected = baseline_compute(input[0], input[1]);
    const int actual = obfuscated_compute(input[0], input[1]);
    if (expected != actual) {
      std::printf(
          "SELFTEST FAIL: DemoCompute(%d,%d) baseline=%d obfuscated=%d\n",
          input[0], input[1], expected, actual);
      FreeLibrary(obfuscated);
      FreeLibrary(baseline);
      return 6;
    }
  }

  const char* baseline_text = baseline_banner();
  const char* obfuscated_text = obfuscated_banner();
  if (!baseline_text || !obfuscated_text ||
      std::strcmp(baseline_text, obfuscated_text) != 0) {
    std::printf("SELFTEST FAIL: DemoBanner mismatch\n");
    FreeLibrary(obfuscated);
    FreeLibrary(baseline);
    return 7;
  }

  std::printf("SELFTEST PASS: %zu compute cases and banner match\n",
              sizeof(inputs) / sizeof(inputs[0]));
  std::printf("BANNER: %s\n", obfuscated_text);

  FreeLibrary(obfuscated);
  FreeLibrary(baseline);
  return 0;
}
