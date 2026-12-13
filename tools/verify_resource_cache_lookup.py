"""Differentially verify the resource cursor cache-tag lookup."""
import hashlib
import json
import os
import struct
import subprocess
from pathlib import Path

from dol import Dol
from ppc_harness import ROOT, PowerPCMachine, load_default_tools

NAME = "func_8000A00C"
ADDRESS = 0x8000A00C
REPORT = ROOT / "build/research/resource-cache-lookup-verification.json"
OWNER = 0x81680000
CURSOR = 0x81681000
GLOBAL_OWNER = 0x800FC2A8
MISS_COUNT = 0x800FC2AC


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def build_candidate():
    zig, linker = load_default_tools()
    out = ROOT / "build/research"
    out.mkdir(parents=True, exist_ok=True)
    env = os.environ.copy()
    for key, name in (("ZIG_GLOBAL_CACHE_DIR", "resource-cache-zig-global"),
                      ("ZIG_LOCAL_CACHE_DIR", "resource-cache-zig-local")):
        cache = ROOT / "build" / name
        cache.mkdir(parents=True, exist_ok=True)
        env[key] = str(cache)
    source = ROOT / "research/engine_io_candidates.cpp"
    obj = out / "engine_io_resource_cache.o"
    subprocess.run([
        str(zig), "c++", "-target", "powerpc-freestanding-none", "-O2",
        "-ffreestanding", "-fno-exceptions", "-fno-rtti", "-fno-stack-protector",
        "-ffp-contract=off", "-fno-vectorize", "-fno-slp-vectorize", "-fno-pic",
        "-ffunction-sections", "-nostdlib", "-I", str(ROOT), "-I", str(ROOT / "include"),
        "-c", str(source), "-o", str(obj),
    ], cwd=ROOT, env=env, check=True)
    elf = out / "resource_cache_lookup.elf"
    subprocess.run([
        str(linker), "-m", "elf32ppc", "-T", str(ROOT / "research/resource_cache.ld"),
        "--gc-sections", "-u", NAME, str(obj), "-o", str(elf),
    ], cwd=ROOT, check=True)
    return elf


def main():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(json.dumps({"status": "not_verified"}, indent=2) + "\n")
    elf = build_candidate()
    dol_path = ROOT / "baserom.dol"
    dol = Dol(dol_path)
    functions = {NAME: (ADDRESS, "gpr")}
    original = PowerPCMachine(dol, functions)
    candidate = PowerPCMachine(dol, functions, elf=elf, use_original_symbols=True)
    results = []

    case_index = 0
    for offset in (2, 4, 6, 0x20):
        for tag in (0xDEAD, 0, 0xBEEF, 0xFFFF):
            for count in (0, 7, 0xFFFFFFFF):
                owner = OWNER + case_index * 0x100
                cursor = CURSOR + case_index * 0x100
                case_index += 1
                for machine in (original, candidate):
                    machine.cpu.mem_write(owner, bytes(0x20))
                    machine.cpu.mem_write(owner + 8, struct.pack(">I", cursor))
                    machine.cpu.mem_write(cursor, bytes(0x40))
                    machine.cpu.mem_write(cursor + offset - 2, struct.pack(">H", tag))
                    machine.cpu.mem_write(GLOBAL_OWNER, struct.pack(">I", 0x81234567))
                    machine.cpu.mem_write(MISS_COUNT, struct.pack(">I", count))

                values = []
                for machine in (original, candidate):
                    result = machine.call(NAME, owner, offset)
                    global_owner = struct.unpack(">I", bytes(machine.cpu.mem_read(GLOBAL_OWNER, 4)))[0]
                    misses = struct.unpack(">I", bytes(machine.cpu.mem_read(MISS_COUNT, 4)))[0]
                    values.append((result, global_owner, misses,
                                   bytes(machine.cpu.mem_read(cursor, 0x40))))

                if values[0] != values[1]:
                    raise AssertionError({"offset": offset, "tag": tag,
                                          "miss_count": count,
                                          "original": [*values[0][:3], values[0][3].hex()],
                                          "candidate": [*values[1][:3], values[1][3].hex()]})
                expected_hit = 1 if tag == 0xDEAD else 0
                expected_owner = 0x81234567 if expected_hit else owner
                expected_count = count if expected_hit else (count + 1) & 0xFFFFFFFF
                if values[0][:3] != (expected_hit, expected_owner, expected_count):
                    raise AssertionError({"offset": offset, "tag": tag,
                                          "result": values[0][:3],
                                          "expected": (expected_hit, expected_owner, expected_count)})
                results.append({"offset": offset, "tag": tag,
                                "initial_miss_count": count,
                                "result": expected_hit,
                                "owner_after": expected_owner,
                                "miss_count_after": expected_count})

    source_files = (
        "baserom.dol", "research/engine_io_candidates.cpp",
        "research/resource_cache.ld", "tools/verify_resource_cache_lookup.py",
        "tools/ppc_harness.py", "tools/dol.py",
    )
    report = {
        "status": "passed", "dol_sha1": dol.sha1,
        "source_sha256": {path: sha256(ROOT / path) for path in source_files},
        "elf_path": "build/research/resource_cache_lookup.elf",
        "elf_sha256": sha256(elf), "per_function": {NAME: len(results)},
        "per_function_addresses": {NAME: ADDRESS}, "cases": results,
        "scope": "DOL and C candidate agree on sentinel hit/miss return, global owner update, wrapping miss counter, and unchanged cursor bytes across four offsets, four tag values, and three counter states",
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({"status": report["status"], "function": NAME,
                      "comparisons": len(results), "report": str(REPORT)}, indent=2))


if __name__ == "__main__":
    main()
