"""Differentially verify object-list allocation and virtual initialization."""
import hashlib
import json
import os
import struct
import subprocess

from dol import Dol
from ppc_harness import ROOT, PowerPCMachine, load_default_tools

NAME, ADDRESS, ALLOC = "func_8000A154", 0x8000A154, 0x800C6F80
LIST, TABLE, DESCRIPTOR, OBJECTS, OBJECT_DESCRIPTOR = (
    0x816A0000, 0x816A1000, 0x816A2000, 0x816B0000, 0x816C0000)
CREATE, INITIALIZE, RECORDER = 0x81810000, 0x81811000, 0x81820000
CREATE_COUNT, CREATE_THIS, INIT_COUNT, INIT_THIS, ALLOC_SIZE = 0, 4, 8, 12, 16
REPORT = ROOT / "build/research/object-list-initialize-verification.json"


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def build_candidate():
    zig, linker = load_default_tools()
    out = ROOT / "build/research"
    out.mkdir(parents=True, exist_ok=True)
    env = os.environ.copy()
    for key, name in (("ZIG_GLOBAL_CACHE_DIR", "object-list-init-zig-global"),
                      ("ZIG_LOCAL_CACHE_DIR", "object-list-init-zig-local")):
        cache = ROOT / "build" / name
        cache.mkdir(parents=True, exist_ok=True)
        env[key] = str(cache)
    source = ROOT / "research/object_list_initialize_candidates.cpp"
    obj, elf = out / "object_list_initialize.o", out / "object_list_initialize.elf"
    subprocess.run([
        str(zig), "c++", "-target", "powerpc-freestanding-none", "-O2",
        "-ffreestanding", "-fno-exceptions", "-fno-rtti", "-fno-stack-protector",
        "-fno-pic", "-ffunction-sections", "-nostdlib", "-c", str(source),
        "-o", str(obj),
    ], cwd=ROOT, env=env, check=True)
    subprocess.run([
        str(linker), "-m", "elf32ppc", "-T", str(ROOT / "research/object_list_initialize.ld"),
        "--gc-sections", "-u", NAME, str(obj), "-o", str(elf),
    ], cwd=ROOT, check=True)
    return elf


def write_words(machine, address, words):
    machine.cpu.mem_write(address, struct.pack(">" + "I" * len(words), *words))


def install_stubs(machine):
    # Allocator records size and returns the test table.
    write_words(machine, ALLOC, (
        0x3CC08182, 0x60C60000, 0x90660010,
        0x3C60816A, 0x60631000, 0x4E800020,
    ))
    # Create callback: record this/count, then return OBJECTS + count * 0x100.
    write_words(machine, CREATE, (
        0x3CC08182, 0x60C60000, 0x80E60000, 0x90660004,
        0x39070001, 0x91060000, 0x1CE70100, 0x3C60816B,
        0x7C633A14, 0x4E800020,
    ))
    # Object initializer records invocation count and final this pointer.
    write_words(machine, INITIALIZE, (
        0x3CC08182, 0x60C60000, 0x80E60008, 0x38E70001,
        0x90E60008, 0x9066000C, 0x4E800020,
    ))


def prepare(machine, capacity, seed):
    machine.cpu.mem_write(LIST, bytes(0x40))
    machine.cpu.mem_write(LIST + 1, bytes((capacity,)))
    machine.cpu.mem_write(LIST + 8, DESCRIPTOR.to_bytes(4, "big"))
    machine.cpu.mem_write(TABLE, bytes([0xCD]) * 0x100)
    machine.cpu.mem_write(RECORDER, bytes(0x20))
    list_offset = (-8, 0, 0x18, 0x30)[seed % 4]
    machine.cpu.mem_write(DESCRIPTOR, bytes(0x20))
    machine.cpu.mem_write(DESCRIPTOR + 8, (list_offset & 0xFFFF).to_bytes(2, "big"))
    machine.cpu.mem_write(DESCRIPTOR + 0x0C, CREATE.to_bytes(4, "big"))
    object_offsets = []
    for index in range(capacity):
        obj = OBJECTS + index * 0x100
        desc = OBJECT_DESCRIPTOR + index * 0x40
        offset = (-4, 0, 0x14, 0x2C)[(index + seed) % 4]
        object_offsets.append(offset)
        machine.cpu.mem_write(obj, bytes(0x60))
        machine.cpu.mem_write(obj + 0x10, desc.to_bytes(4, "big"))
        machine.cpu.mem_write(desc, bytes(0x30))
        machine.cpu.mem_write(desc + 0x10, (offset & 0xFFFF).to_bytes(2, "big"))
        machine.cpu.mem_write(desc + 0x14, INITIALIZE.to_bytes(4, "big"))
    install_stubs(machine)
    return list_offset, object_offsets


def main():
    elf = build_candidate()
    dol = Dol(ROOT / "baserom.dol")
    functions = {NAME: (ADDRESS, None)}
    original = PowerPCMachine(dol, functions)
    candidate = PowerPCMachine(dol, functions, elf=elf, use_original_symbols=False)
    cases = []
    for capacity in (0, 1, 2, 5, 9):
        for seed in range(4):
            prepared = [prepare(machine, capacity, seed) for machine in (original, candidate)]
            for machine in (original, candidate):
                machine.call(NAME, LIST)
            observations = []
            for machine in (original, candidate):
                list_state = bytes(machine.cpu.mem_read(LIST, 12))
                table_state = bytes(machine.cpu.mem_read(TABLE, 0x100))
                recorder = bytes(machine.cpu.mem_read(RECORDER, 20))
                observations.append((list_state, table_state, recorder))
            if observations[0] != observations[1]:
                raise AssertionError({"capacity": capacity, "seed": seed,
                                      "observed": [tuple(x.hex() for x in o) for o in observations]})
            list_offset, object_offsets = prepared[0]
            expected_table = bytearray([0xCD] * 0x100)
            for index in range(capacity):
                expected_table[index * 4:index * 4 + 4] = (OBJECTS + index * 0x100).to_bytes(4, "big")
            state = observations[0][0]
            rec = observations[0][2]
            counts = tuple(int.from_bytes(rec[offset:offset + 4], "big")
                           for offset in (CREATE_COUNT, INIT_COUNT))
            allocator_size = int.from_bytes(rec[ALLOC_SIZE:ALLOC_SIZE + 4], "big")
            last_create_this = int.from_bytes(rec[CREATE_THIS:CREATE_THIS + 4], "big")
            last_init_this = int.from_bytes(rec[INIT_THIS:INIT_THIS + 4], "big")
            expected_last_create = (LIST + list_offset) & 0xFFFFFFFF if capacity else 0
            expected_last_init = ((OBJECTS + (capacity - 1) * 0x100 + object_offsets[-1]) & 0xFFFFFFFF
                                  if capacity else 0)
            if (state[0] != 0 or int.from_bytes(state[4:8], "big") != TABLE or
                    observations[0][1] != bytes(expected_table) or counts != (capacity, capacity) or
                    allocator_size != capacity * 4 or last_create_this != expected_last_create or
                    last_init_this != expected_last_init):
                raise AssertionError({"capacity": capacity, "seed": seed, "list_state": state.hex(),
                                      "counts": counts, "allocator_size": allocator_size,
                                      "last_create_this": hex(last_create_this),
                                      "last_init_this": hex(last_init_this)})
            cases.append({"capacity": capacity, "seed": seed, "allocator_size": allocator_size,
                          "create_calls": counts[0], "initialize_calls": counts[1]})

    files = ("baserom.dol", "research/object_list_initialize_candidates.cpp",
             "research/object_list_initialize.ld", "tools/verify_object_list_initialize.py",
             "tools/ppc_harness.py", "tools/dol.py")
    report = {
        "status": "passed", "dol_sha1": dol.sha1,
        "source_sha256": {path: sha256(ROOT / path) for path in files},
        "elf_path": "build/research/object_list_initialize.elf", "elf_sha256": sha256(elf),
        "per_function": {NAME: len(cases)}, "per_function_addresses": {NAME: ADDRESS},
        "cases": cases,
        "scope": "Original and C initializer matched 20 cases over capacities 0, 1, 2, 5 and 9 with four signed offset/data configurations. A fixed allocator and two virtual callback recorders are used identically in both runs; verified outputs include allocation size, table entries, call counts and final callback this pointers.",
    }
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({"status": "passed", "function": NAME,
                      "comparisons": len(cases), "report": str(REPORT)}, indent=2))


if __name__ == "__main__":
    main()
