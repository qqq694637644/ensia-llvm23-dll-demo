"""Stage an LLVM library SDK for MSVC consumers, without command-line tools."""

import re
import shutil
import sys
from pathlib import Path


def stage(root: Path, sdk: Path) -> None:
    # Keep the official distribution intact for jobs that actually run Clang.
    for subdir in ("include/llvm", "include/llvm-c", "lib/cmake/llvm"):
        shutil.copytree(root / subdir, sdk / subdir)

    # The install export checks every imported file at configure time. Drop
    # executable configurations as a whole, retaining all library checks.
    cmake = sdk / "lib/cmake/llvm"
    configs = list(cmake.glob("LLVMExports-*.cmake"))
    if not configs:
        raise RuntimeError("Missing LLVM target exports")
    files = set()
    for config in configs:
        data = config.read_text(encoding="utf-8")
        blocks = re.split(r"(?m)(?=^# Import target |^set\(CMAKE_IMPORT_FILE_VERSION\))", data)
        kept = []
        for block in blocks:
            if re.search(r'IMPORTED_LOCATION_\w+\s+"\$\{_IMPORT_PREFIX\}/bin/[^"]+\.exe"', block, re.I):
                continue
            kept.append(block)
        data = "".join(kept)
        config.write_text(data, encoding="utf-8")
        files.update(re.findall(r'\$\{_IMPORT_PREFIX\}/((?:lib|bin)/[^"]+\.(?:lib|dll))"', data, re.I))

    if not any(name.lower() == "lib/llvmcore.lib" for name in files):
        raise RuntimeError("Unrecognized LLVM library export format")
    for name in sorted(files):
        dest = sdk / name
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(root / name, dest)
    size = sum(f.stat().st_size for f in sdk.rglob("*") if f.is_file())
    print(f"LLVM library SDK: {len(files)} libraries, {size / 2**20:.1f} MiB before compression")


if __name__ == "__main__":
    stage(Path(sys.argv[1]), Path(sys.argv[2]))
