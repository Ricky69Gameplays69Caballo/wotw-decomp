"""Differentially verify the active-record predicate for a resource list."""
import hashlib
import json
import os
import struct
import subprocess
from pathlib import Path

from dol import Dol
from ppc_harness import ROOT, PowerPCMachine, load_default_tools

NAME = "func_8000A488"
ADDRESS = 0x8000A488
REPORT = ROOT / "build/research/resource-list-predicate-verification.json"
LIST = 0x816A0000
TABLE = 0x816A1000
RECORDS = 0x816A3000


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def build_candidate():
    zig, linker = load_default_tools()
    out = ROOT / "build/research"
    out.mkdir(parents=True, exist_ok=True)
    env = os.environ.copy()
    for key, name in (("ZIG_GLOBAL_CACHE_DIR", "resource-list-zig-global"),
                      ("ZIG_LOCAL_CACHE_DIR", "resource-list-zig-local")):
        cache = ROOT / "build" / name
        cache.mkdir(parents=True, exist_ok=True)
        env[key] = str(cache)
    source = ROOT / "research/engine_io_candidates.cpp"
    obj = out / "engine_io_resource_list.o"
    subprocess.run([
        str(zig), "c++", "-target", "powerpc-freestanding-none", "-O2",
        "-ffreestanding", "-fno-exceptions", "-fno-rtti", "-fno-stack-protector",
        "-ffp-contract=off", "-fno-vectorize", "-fno-slp-vectorize", "-fno-pic",
        "-ffunction-sections", "-nostdlib", "-I", str(ROOT), "-I", str(ROOT / "include"),
        "-c", str(source), "-o", str(obj),
    ], cwd=ROOT, env=env, check=True)
    elf = out / "resource_list_predicate.elf"
    subprocess.run([
        str(linker), "-m", "elf32ppc", "-T", str(ROOT / "research/resource_list.ld"),
        "--gc-sections", "-u", NAME, str(obj), "-o", str(elf),
    ], cwd=ROOT, check=True)
    return elf


def prepare(machine, count, active_indices):
    machine.cpu.mem_write(LIST, bytes(0x20))
    machine.cpu.mem_write(LIST + 1, bytes((count,)))
    machine.cpu.mem_write(LIST + 4, struct.pack(">I", TABLE))
    entries = bytearray()
    for index in range(255):
        record = RECORDS + index * 0x20
        entries += struct.pack(">I", record)
        machine.cpu.mem_write(record, bytes(0x20))
        machine.cpu.mem_write(record + 0x0c,
                              struct.pack(">I", 1 if index in active_indices else 0))
    machine.cpu.mem_write(TABLE, bytes(entries))


def snapshot(machine, count):
    return (bytes(machine.cpu.mem_read(LIST, 0x20)),
            bytes(machine.cpu.mem_read(TABLE, max(count, 1) * 4)),
            bytes(machine.cpu.mem_read(RECORDS, max(count, 1) * 0x20)))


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
    scenarios = []
    for count in (0, 1, 2, 7, 16, 255):
        scenarios.extend((count, pattern) for pattern in ("none", "first", "last", "alternating"))

    for count, pattern in scenarios:
        if pattern == "none":
            active = set()
        elif pattern == "first":
            active = {0} if count else set()
        elif pattern == "last":
            active = {count - 1} if count else set()
        else:
            active = set(range(0, count, 2))
        for machine in (original, candidate):
            prepare(machine, count, active)
        observed = []
        states = []
        for machine in (original, candidate):
            observed.append(machine.call(NAME, LIST))
            states.append(snapshot(machine, count))
        if observed[0] != observed[1] or states[0] != states[1]:
            raise AssertionError({"count": count, "pattern": pattern,
                                  "original": observed[0], "candidate": observed[1]})
        expected = int(bool(active))
        if observed[0] != expected:
            raise AssertionError({"count": count, "pattern": pattern,
                                  "observed": observed[0], "expected": expected})
        results.append({"count": count, "pattern": pattern, "result": expected})

    source_files = (
        "baserom.dol", "research/engine_io_candidates.cpp",
        "research/resource_list.ld", "tools/verify_resource_list_predicate.py",
        "tools/ppc_harness.py", "tools/dol.py",
    )
    report = {
        "status": "passed", "dol_sha1": dol.sha1,
        "source_sha256": {path: sha256(ROOT / path) for path in source_files},
        "elf_path": "build/research/resource_list_predicate.elf",
        "elf_sha256": sha256(elf), "per_function": {NAME: len(results)},
        "per_function_addresses": {NAME: ADDRESS}, "cases": results,
        "scope": "original and C candidate agree on list-presence result and make no memory changes for six active counts, including 255, with no active entries, first/last active entries, and alternating active entries",
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({"status": report["status"], "function": NAME,
                      "comparisons": len(results), "report": str(REPORT)}, indent=2))


if __name__ == "__main__":
    main()
