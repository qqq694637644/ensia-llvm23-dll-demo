# ensia-llvm23-dll-demo

在 GitHub Actions 的 Windows runner 上，使用**官方预编译 LLVM 23.1.7** 和 **Ensia Pass 插件**，编译一个 Win32 x86 C++ DLL 的完整演示工程。

不编译 LLVM，不修改 LLVM 源码树，不在本机安装构建依赖。

## 产物

每次成功运行 `Build Win32 DLL with Ensia LLVM 23` workflow 后，artifact 包含：

- `demo_baseline.dll`：普通编译的 32 位 DLL
- `demo_obfuscated.dll`：加载 Ensia 插件后编译的 32 位 DLL
- `selftest.exe`：32 位运行时对照测试程序
- `Ensia.dll`：本次流程构建或缓存恢复的 Ensia 插件
- `verification.json`：PE 架构、DLL 标志、代码段大小变化、Ensia trace 的验证结果
- `build.log`、`cmake-configure.log`、`selftest.log`
- 两个 DLL 的 `llvm-objdump` 反汇编文本和 `llvm-readobj` 文件头文本

## 流程设计

### 1. 官方 LLVM 23.1.7

runner 下载 LLVM 官方 GitHub Release 的 Windows x64 包：

```text
clang+llvm-23.1.7-x86_64-pc-windows-msvc.tar.zst
```

下载后校验固定的 SHA-256，再解压到 `.toolchain/llvm-23.1.7/`。整个解压目录由 `actions/cache` 缓存，后续运行直接恢复。

### 2. Ensia 插件

Ensia 固定在提交：

```text
4e1466b267ff554e5ac550d33c34a4cb5e177279
```

插件使用 runner 上的 MSVC x64 环境编译。由于官方 LLVM 23 Windows 包没有随包提供 zlib、zstd、libxml2 静态库，流程使用 runner 预装的 vcpkg 安装：

```text
zlib zstd libxml2 --triplet x64-windows-static
```

`ci/cmake-preload.cmake` 处理两个已知的 CMake 依赖发现问题：

- vcpkg 静态 zlib 的文件名是 `zs.lib`，需要显式让 `FindZLIB` 找到
- zstd 的 CMake config 需要先于 LLVM 配置加载，提供 `zstd::libzstd_static`

插件构建完成后缓存为 `.cache/ensia/Ensia.dll`，后续运行不重复编译。

### 3. 编译 Win32 x86 DLL

`cmake/toolchain-ensia-x86.cmake` 指向官方 LLVM 的 `clang-cl.exe`，并强制：

```text
--target=i686-pc-windows-msvc
/MACHINE:X86
/MT
```

`demo_obfuscated.dll` 通过：

```text
/clang:-fpass-plugin=<path>/Ensia.dll
```

加载插件。实测 i386 上 Ensia 的控制流平坦化与指令替换都会产生错误代码（`selftest` 能复现计算结果不一致），因此 `ensia.toml` 的稳定基线只启用字符串加密；替换、MBA、分块、常量加密、控制流平坦化、反调试、反 Hook、向量混淆和混沌状态机均关闭。

## 验证

`scripts/verify.py` 检查：

- 两个 DLL 的 PE Machine 均为 `0x014c`（x86）
- 两个文件均带 DLL 标志
- 混淆版 `.text` 段大于普通版
- 编译日志包含 `-fpass-plugin` 和 Ensia trace 标记
- 32 位 `selftest.exe` 加载两个 DLL，对导出的 `DemoCompute` 和 `DemoBanner` 做结果对照，输出 `SELFTEST PASS`

## 手动运行

在仓库的 **Actions** 页面选择 `Build Win32 DLL with Ensia LLVM 23`，点击 **Run workflow**。本机只用于编辑和推送仓库，不参与编译。

## 说明

- Ensia 的 i386 支持等级是 Tier 2，首个示例有意避开高强度反调试和向量路径。
- Ensia 使用 AGPL-3.0 许可证。使用或分发其代码前请阅读上游许可证。
