#include <windows.h>

#include <cstdint>

static volatile uint32_t g_side_effect = 0;

extern "C" __declspec(dllexport) int __cdecl DemoCompute(int a, int b) {
  uint32_t x = static_cast<uint32_t>(a) ^ 0x13579BDFu;
  const uint32_t y = static_cast<uint32_t>(b);

  // Volatile stores keep both runtime branches in the final /O2 IR so the
  // flattening pass sees a real multi-block CFG instead of one straight block.
  if (a < b) {
    x = x * 3u + y;
    g_side_effect = x;
  } else {
    x ^= (y << 3) + 0x5A5A5A5Au;
    g_side_effect = x ^ 1u;
  }

  if (((static_cast<uint32_t>(a) ^ y) & 1u) != 0u) {
    x = (x >> 1) ^ 0x9E3779B9u;
  } else {
    x = (x << 1) + 0x13579BDFu;
  }

  return static_cast<int>(x);
}

extern "C" __declspec(dllexport) const char* __cdecl DemoBanner() {
  static const char banner[] = "Ensia LLVM 23 Win32 x86 DLL obfuscation demo";
  return banner;
}

extern "C" __declspec(dllexport) BOOL __cdecl DemoMessageBox(LPVOID, DWORD) {
  ::MessageBoxA(nullptr, "Ensia LLVM 23 Win32 shellcode", "sRDI MessageBox",
                MB_OK | MB_ICONINFORMATION);
  return TRUE;
}
