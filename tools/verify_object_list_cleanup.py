"""Differentially verify list entry cleanup, table release and optional owner release."""
import hashlib
import json
import os
import struct
import subprocess

from dol import Dol
from ppc_harness import ROOT, PowerPCMachine, load_default_tools

NAME, ADDRESS = "func_8000A09C", 0x8000A09C
FREE_TABLE, FREE_LIST = 0x800C6FF0, 0x800C6FC8
LIST, TABLE, OBJECTS, DISPATCH = 0x816A0000, 0x816A1000, 0x816B0000, 0x816C0000
RECORDER, CALLBACK = 0x81820000, 0x81810000
COUNT, LAST_THIS, LAST_ARG = 0, 4, 8
TABLE_FREE_COUNT, TABLE_FREE_PTR = 12, 16
LIST_FREE_COUNT, LIST_FREE_PTR = 20, 24
REPORT = ROOT / "build/research/object-list-cleanup-verification.json"


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def build_candidate():
    zig, linker = load_default_tools()
    out = ROOT / "build/research"
    out.mkdir(parents=True, exist_ok=True)
    env = os.environ.copy()
    for key, name in (("ZIG_GLOBAL_CACHE_DIR", "object-list-cleanup-zig-global"),
                      ("ZIG_LOCAL_CACHE_DIR", "object-list-cleanup-zig-local")):
        cache = ROOT / "build" / name
        cache.mkdir(parents=True, exist_ok=True)
        env[key] = str(cache)
    source = ROOT / "research/object_list_cleanup_candidates.cpp"
    obj, elf = out / "object_list_cleanup.o", out / "object_list_cleanup.elf"
    subprocess.run([
        str(zig), "c++", "-target", "powerpc-freestanding-none", "-O2",
        "-ffreestanding", "-fno-exceptions", "-fno-rtti", "-fno-stack-protector",
        "-fno-pic", "-ffunction-sections", "-nostdlib", "-c", str(source),
        "-o", str(obj),
    ], cwd=ROOT, env=env, check=True)
    subprocess.run([
        str(linker), "-m", "elf32ppc", "-T", str(ROOT / "research/object_list_cleanup.ld"),
        "--gc-sections", "-u", NAME, str(obj), "-o", str(elf),
    ], cwd=ROOT, check=True)
    return elf


def write_words(machine, address, words):
    machine.cpu.mem_write(address, struct.pack(">" + "I" * len(words), *words))


def install_stubs(machine):
    # Per-entry cleanup captures the final this pointer and argument and counts calls.
    write_words(machine, CALLBACK, (
        0x3CC08182, 0x60C60000, 0x80E60000, 0x38E70001, 0x90E60000,
        0x90660004, 0x90860008, 0x4E800020,
    ))
    # Table free captures count and final pointer.
    write_words(machine, FREE_TABLE, (
        0x3CC08182, 0x60C60000, 0x80E6000C, 0x38E70001, 0x90E6000C,
        0x90660010, 0x4E800020,
    ))
    # Optional list free captures count and final pointer.
    write_words(machine, FREE_LIST, (
        0x3CC08182, 0x60C60000, 0x80E60014, 0x38E70001, 0x90E60014,
        0x90660018, 0x4E800020,
    ))


def prepare(machine, count, active_mask, flags, seed, table_exists=True):
    machine.cpu.mem_write(LIST, bytes(0x20))
    machine.cpu.mem_write(LIST + 1, bytes((count,)))
    table_ptr = TABLE if table_exists else 0
    machine.cpu.mem_write(LIST + 4, table_ptr.to_bytes(4, "big"))
    machine.cpu.mem_write(LIST + 8, (0xDEADBEEF).to_bytes(4, "big"))
    machine.cpu.mem_write(TABLE, bytes(0x400))
    machine.cpu.mem_write(RECORDER, bytes(32))
    for index in range(count):
        if active_mask & (1 << index):
            entry = OBJECTS + index * 0x100
            dispatch = DISPATCH + index * 0x40
            machine.cpu.mem_write(TABLE + index * 4, entry.to_bytes(4, "big"))
            machine.cpu.mem_write(entry, ((0xB1600000 + seed * 0x100 + index) & 0xFFFFFFFF).to_bytes(4, "big"))
            machine.cpu.mem_write(entry + 0x10, dispatch.to_bytes(4, "big"))
            offset = (-8, 0, 0x20, 0x38)[(seed + index) % 4]
            machine.cpu.mem_write(dispatch + 8, (offset & 0xFFFF).to_bytes(2, "big"))
            machine.cpu.mem_write(dispatch + 0x0C, CALLBACK.to_bytes(4, "big"))
        else:
            machine.cpu.mem_write(TABLE + index * 4, bytes(4))
    install_stubs(machine)
    return flags


def snapshot(machine, count):
    table = int.from_bytes(machine.cpu.mem_read(LIST + 4, 4), "big")
    entries = bytes(machine.cpu.mem_read(table, max(count, 1) * 4)) if table else b""
    list_bytes = bytes(machine.cpu.mem_read(LIST, 12))
    record = bytes(machine.cpu.mem_read(RECORDER, 28))
    return list_bytes, entries, record


def main():
    elf = build_candidate()
    dol = Dol(ROOT / "baserom.dol")
    functions = {NAME: (ADDRESS, None)}
    original = PowerPCMachine(dol, functions)
    candidate = PowerPCMachine(dol, functions, elf=elf, use_original_symbols=False)
    scenarios = []
    for count in (0, 1, 3, 6):
        patterns = (0, (1 << count) - 1, sum(1 << i for i in range(0, count, 2)))
        for active_mask in patterns:
            for flags in (0, 1, 2, 3):
                scenarios.append((count, active_mask, flags, len(scenarios), True))
    scenarios += [(0, 0, 0, 101, False), (0, 0, 1, 102, False)]
    cases = []
    for count, active_mask, flags, seed, table_exists in scenarios:
        for machine in (original, candidate):
            prepare(machine, count, active_mask, flags, seed, table_exists)
        machine_snapshots = []
        for machine in (original, candidate):
            machine.call(NAME, LIST, flags)
            machine_snapshots.append(snapshot(machine, count))
        if machine_snapshots[0] != machine_snapshots[1]:
            raise AssertionError({"count": count, "active_mask": active_mask,
                                  "flags": flags, "observed": machine_snapshots})
        expected_calls = active_mask.bit_count()
        record = machine_snapshots[0][2]
        callback_count = int.from_bytes(record[COUNT:COUNT + 4], "big")
        table_free_count = int.from_bytes(record[TABLE_FREE_COUNT:TABLE_FREE_COUNT + 4], "big")
        list_free_count = int.from_bytes(record[LIST_FREE_COUNT:LIST_FREE_COUNT + 4], "big")
        if callback_count != expected_calls or table_free_count != int(table_exists) or list_free_count != (flags & 1):
            raise AssertionError({"count": count, "active_mask": active_mask, "flags": flags,
                                  "observed_counts": (callback_count, table_free_count, list_free_count),
                                  "expected_counts": (expected_calls, int(table_exists), flags & 1)})
        expected_entries = bytes(count * 4)
        if table_exists and machine_snapshots[0][1][:count * 4] != expected_entries:
            raise AssertionError({"count": count, "active_mask": active_mask,
                                  "remaining_entries": machine_snapshots[0][1].hex()})
        cases.append({"count": count, "active_mask": active_mask, "flags": flags,
                      "table_exists": table_exists, "cleanup_calls": callback_count,
                      "table_free_calls": table_free_count, "list_free_calls": list_free_count})

    files = ("baserom.dol", "research/object_list_cleanup_candidates.cpp",
             "research/object_list_cleanup.ld", "tools/verify_object_list_cleanup.py",
             "tools/ppc_harness.py", "tools/dol.py")
    report = {
        "status": "passed", "dol_sha1": dol.sha1,
        "source_sha256": {path: sha256(ROOT / path) for path in files},
        "elf_path": "build/research/object_list_cleanup.elf", "elf_sha256": sha256(elf),
        "per_function": {NAME: len(cases)}, "per_function_addresses": {NAME: ADDRESS},
        "cases": cases,
        "scope": "Original and C cleanup matched memory changes and controlled call traces over 50 cases spanning zero/one/multiple entries, null and populated slots, cleanup flags, and null/non-null backing tables. Virtual cleanup and two free routines are replaced by identical recorders in both executions.",
    }
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({"status": "passed", "function": NAME,
                      "comparisons": len(cases), "report": str(REPORT)}, indent=2))


if __name__ == "__main__":
    main()
