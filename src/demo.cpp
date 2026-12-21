#include <cstdint>

extern "C" __declspec(dllexport) int __cdecl DemoCompute(int a, int b) {
  uint32_t x = static_cast<uint32_t>(a) ^ 0x13579BDFu;
  const uint32_t y = static_cast<uint32_t>(b);

  for (uint32_t i = 0; i < 12; ++i) {
    if ((i & 1u) == 0u) {
      x = x * 3u + y + i;
    } else {
      x ^= y + i * 7u;
    }
  }

  if (x & 0x80000000u) {
    x = (x >> 1) ^ 0x5A5A5A5Au;
  } else {
    x = (x << 1) + 0x10203040u;
  }

  return static_cast<int>(x);
}

extern "C" __declspec(dllexport) const char* __cdecl DemoBanner() {
  static const char banner[] = "Ensia LLVM 23 Win32 x86 DLL obfuscation demo";
  return banner;
}
