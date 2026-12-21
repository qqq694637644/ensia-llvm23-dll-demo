#!/usr/bin/env python3
"""Validate the two DLL artifacts and the obfuscation evidence."""

from __future__ import annotations

import argparse
import json
import re
import struct
import sys
from pathlib import Path


def u16(data: bytes, offset: int) -> int:
    return struct.unpack_from("<H", data, offset)[0]


def u32(data: bytes, offset: int) -> int:
    return struct.unpack_from("<I", data, offset)[0]


def pe_info(path: Path) -> dict:
    data = path.read_bytes()
    if len(data) < 0x40 or data[:2] != b"MZ":
        raise ValueError(f"{path}: missing MZ header")
    pe_offset = u32(data, 0x3C)
    if data[pe_offset : pe_offset + 4] != b"PE\0\0":
        raise ValueError(f"{path}: missing PE signature")

    coff = pe_offset + 4
    machine = u16(data, coff)
    number_of_sections = u16(data, coff + 2)
    optional_header_size = u16(data, coff + 16)
    characteristics = u16(data, coff + 18)
    optional = coff + 20
    optional_magic = u16(data, optional)
    section_table = optional + optional_header_size

    sections = []
    for index in range(number_of_sections):
        entry = section_table + index * 40
        raw_name = data[entry : entry + 8].split(b"\0", 1)[0]
        name = raw_name.decode("ascii", errors="replace")
        virtual_size = u32(data, entry + 8)
        virtual_address = u32(data, entry + 12)
        raw_size = u32(data, entry + 16)
        raw_pointer = u32(data, entry + 20)
        sections.append(
            {
                "name": name,
                "virtual_size": virtual_size,
                "virtual_address": virtual_address,
                "raw_size": raw_size,
                "raw_pointer": raw_pointer,
            }
        )

    text_sections = [section for section in sections if section["name"] == ".text"]
    return {
        "path": str(path.resolve()),
        "file_size": len(data),
        "machine": machine,
        "machine_hex": f"0x{machine:04x}",
        "is_x86": machine == 0x014C,
        "is_dll": bool(characteristics & 0x2000),
        "is_executable": bool(characteristics & 0x0002),
        "optional_magic_hex": f"0x{optional_magic:04x}",
        "section_count": number_of_sections,
        "text_raw_size": sum(section["raw_size"] for section in text_sections),
        "text_virtual_size": sum(section["virtual_size"] for section in text_sections),
        "sections": sections,
    }


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="replace")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--baseline", required=True, type=Path)
    parser.add_argument("--obfuscated", required=True, type=Path)
    parser.add_argument("--build-log", required=True, type=Path)
    parser.add_argument("--selftest-log", required=True, type=Path)
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()

    baseline = pe_info(args.baseline)
    obfuscated = pe_info(args.obfuscated)

    build_log = read_text(args.build_log)
    selftest_log = read_text(args.selftest_log)

    pass_names = sorted(set(re.findall(r"Running ([A-Za-z0-9_]+) On ", build_log)))
    marker_count = len(re.findall(r"\[OLLVM-Next\]", build_log))
    plugin_flag_seen = "-fpass-plugin" in build_log and "Ensia.dll" in build_log
    selftest_pass = "SELFTEST PASS" in selftest_log

    base_text = baseline["text_raw_size"]
    obf_text = obfuscated["text_raw_size"]
    text_ratio = (obf_text / base_text) if base_text else 0.0

    checks = {
        "baseline_is_x86": baseline["is_x86"],
        "baseline_is_dll": baseline["is_dll"],
        "obfuscated_is_x86": obfuscated["is_x86"],
        "obfuscated_is_dll": obfuscated["is_dll"],
        "plugin_flag_seen_in_build_log": plugin_flag_seen,
        "ensia_trace_seen_in_build_log": marker_count > 0,
        "ensia_transform_ran_on_function": bool(pass_names),
        "control_flow_flattening_applied": "ControlFlowFlattening" in pass_names,
        "obfuscated_text_larger_than_baseline": obf_text > base_text,
        "selftest_pass": selftest_pass,
    }

    report = {
        "passed": all(checks.values()),
        "checks": checks,
        "baseline": baseline,
        "obfuscated": obfuscated,
        "text_size_ratio": round(text_ratio, 3),
        "ensia_trace_marker_count": marker_count,
        "ensia_pass_names": pass_names,
        "selftest_pass": selftest_pass,
    }

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps({"passed": report["passed"], "checks": checks, "text_size_ratio": report["text_size_ratio"], "pass_names": pass_names}, indent=2))

    return 0 if report["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
