"""Differentially check the Beach token installer on empty token lists."""
import hashlib
import json
import struct
import sys
from pathlib import Path

from dol import Dol
from ppc_harness import ROOT, PowerPCMachine, load_default_tools, STACK
from unicorn.ppc_const import UC_PPC_REG_1

FUNCTION = "func_80068F14"
ADDRESS = 0x80068F14
SELF = 0x80150000
GAME = 0x80160000
GEOMETRIES = 0x80170000
MODEL = 0x80180000
GROUPS = 0x80181000
DESCRIPTOR = 0x80182000
CONTAINER = 0x80183000
OPCODES = 0x80184000
TOKEN_DATA = 0x80184100
OUTPUT_DESCRIPTORS = 0x80185000
OUTPUT_BUFFER = 0x80186000
SOURCE_BYTES = 0x80187000
REPORT = ROOT / "build/research/beach-token-installer-verification.json"


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text('{"status":"not_verified"}\n', encoding="utf-8")
    zig, linker = load_default_tools()
    source = ROOT / "research/beach_event_candidates.cpp"
    obj = ROOT / "build/research/beach_event_candidates.o"
    elf = ROOT / "build/research/beach_event_candidates.elf"
    lds = ROOT / "build/research/beach_event_candidates.ld"
    lds.write_text("SECTIONS { . = 0x81400000; .text : { *(.text*) } .rodata : { *(.rodata*) } .data : { *(.data*) } .bss : { *(.bss*) *(COMMON) } }\n", encoding="utf-8")
    import os
    import subprocess
    env = os.environ.copy()
    for key, leaf in (("ZIG_GLOBAL_CACHE_DIR", "beach-token-zig-global"),
                      ("ZIG_LOCAL_CACHE_DIR", "beach-token-zig-local")):
        path = ROOT / "build" / leaf
        path.mkdir(parents=True, exist_ok=True)
        env[key] = str(path)
    command = [str(zig), "c++", "-target", "powerpc-freestanding-none", "-O2",
               "-ffreestanding", "-fno-exceptions", "-fno-rtti", "-fno-stack-protector",
               "-ffp-contract=off", "-fno-vectorize", "-fno-slp-vectorize", "-fno-pic",
               "-nostdlib", "-I", str(ROOT), "-I", str(ROOT / "include"),
               "-c", str(source), "-o", str(obj)]
    subprocess.run(command, cwd=ROOT, env=env, check=True)
    subprocess.run([str(linker), "-m", "elf32ppc", "-T", str(lds), str(obj), "-o", str(elf)], check=True)

    dol_path = ROOT / "baserom.dol"
    dol = Dol(dol_path)
    original = PowerPCMachine(dol, {FUNCTION: (ADDRESS, None)})
    candidate = PowerPCMachine(dol, {FUNCTION: (ADDRESS, None)}, elf=elf)
    cases = []

    def configure(machine, geometry_index, initial_byte, positive, count=4):
        cpu = machine.cpu
        cpu.mem_write(0x801A5B44, struct.pack(">I", GAME))
        cpu.mem_write(GAME + 0x1E8, struct.pack(">I", GEOMETRIES))
        cpu.mem_write(GEOMETRIES + geometry_index * 0x9C, struct.pack(">I", MODEL))
        cpu.mem_write(MODEL + 0x20, struct.pack(">I", GROUPS if positive else 0))
        token_groups = 1 if positive else 0
        cpu.mem_write(MODEL + 0x24, struct.pack(">I", token_groups))
        initial = bytearray([initial_byte]) * 0x4700
        initial[0x3F21] = geometry_index
        cpu.mem_write(SELF, bytes(initial))
        if positive:
            # One valid iterator group with a single 0x0B token. The DOL GX
            # parser sees count=4 and a pre-existing output block, avoiding
            # allocator calls while exercising its positive return path.
            cpu.mem_write(GROUPS, struct.pack(">II", DESCRIPTOR, CONTAINER))
            cpu.mem_write(DESCRIPTOR + 8, struct.pack(">I", TOKEN_DATA))
            cpu.mem_write(DESCRIPTOR + 0xC, struct.pack(">I", OPCODES))
            cpu.mem_write(CONTAINER + 0xC, struct.pack(">I", OUTPUT_DESCRIPTORS))
            cpu.mem_write(OPCODES, struct.pack(">IIII", 0x0B, 0, 0xFF, 0))
            source = bytes(((geometry_index * 37 + j * 53 + initial_byte) & 0xFF) for j in range(4))
            cpu.mem_write(TOKEN_DATA, struct.pack(">BBHI", 4, 0, count, SOURCE_BYTES))
            cpu.mem_write(OUTPUT_DESCRIPTORS + 4, struct.pack(">I", OUTPUT_BUFFER))
            cpu.mem_write(OUTPUT_BUFFER, bytes([0xD3]) * 1040)
            cpu.mem_write(SOURCE_BYTES, source)
            for j in range(256):
                initial[0x3F40 + j] = (geometry_index * 37 + j * 53 + initial_byte) & 0xFF
            cpu.mem_write(SELF, bytes(initial))

    for geometry_index in (0, 1, 7, 255):
        for initial_byte in (0, 0x55, 0xFF):
            scenarios = [(False, 0)] + [(True, count) for count in (0, 1, 2, 4, 15, 255)]
            for positive, count in scenarios:
                for machine in (original, candidate):
                    configure(machine, geometry_index, initial_byte, positive, count)
                original.call(FUNCTION, SELF)
                candidate.call(FUNCTION, SELF)
                if original.cpu.reg_read(UC_PPC_REG_1) != STACK or candidate.cpu.reg_read(UC_PPC_REG_1) != STACK:
                    raise AssertionError("stack pointer not restored")
                old = bytes(original.cpu.mem_read(SELF, 0x4700))
                new = bytes(candidate.cpu.mem_read(SELF, 0x4700))
                if old != new:
                    off = next(i for i, (a, b) in enumerate(zip(old, new)) if a != b)
                    raise AssertionError(f"object mismatch index={geometry_index}, byte={initial_byte:#x}, count={count}, offset={off:#x}")
                if positive:
                    old_buffer = bytes(original.cpu.mem_read(OUTPUT_BUFFER, 1040))
                    new_buffer = bytes(candidate.cpu.mem_read(OUTPUT_BUFFER, 1040))
                    if old_buffer != new_buffer:
                        off = next(i for i, (a, b) in enumerate(zip(old_buffer, new_buffer)) if a != b)
                        raise AssertionError(f"token output mismatch index={geometry_index}, byte={initial_byte:#x}, count={count}, offset={off:#x}")
                fixture_ranges = ((GAME, 0x1EC), (GEOMETRIES, 0x9C), (MODEL, 0x28),
                                  (GROUPS, 0x30), (DESCRIPTOR, 0x20), (CONTAINER, 0x10),
                                  (OPCODES, 16), (TOKEN_DATA, 8),
                                  (OUTPUT_DESCRIPTORS, 16), (OUTPUT_BUFFER, 1040))
                for address, length in fixture_ranges:
                    a = bytes(original.cpu.mem_read(address, length))
                    b = bytes(candidate.cpu.mem_read(address, length))
                    if a != b:
                        off = next(i for i, (x, y) in enumerate(zip(a, b)) if x != y)
                        raise AssertionError(f"fixture mismatch at {address + off:#x}")
                cases.append({"geometry_index": geometry_index, "initial_byte": initial_byte,
                              "positive_token": positive, "token_byte_count": count})
    report = {
        "status": "passed",
        "scope": "Compares empty-model-token termination and a positive one-group token path using the original DOL iterator/parser. The positive fixture uses a pre-existing output block, so allocator behavior is outside this routine's exercised path. The byte-copy loop is checked at counts 0, 1, 2, 4, 15 and 255 with object, parser-state and output-buffer comparisons.",
        "dol_sha1": dol.sha1,
        "source_sha256": {"baserom.dol": sha(dol_path), "research/beach_event_candidates.cpp": sha(source),
                          "asm/SpecialEvents/SE_Beach.s": sha(ROOT / "asm/SpecialEvents/SE_Beach.s"),
                          "tools/verify_beach_token_installer.py": sha(Path(__file__)),
                          "build/research/beach_event_candidates.ld": sha(lds)},
        "elf_path": "build/research/beach_event_candidates.elf",
        "object_path": "build/research/beach_event_candidates.o",
        "elf_sha256": sha(elf), "object_sha256": sha(obj),
        "address": ADDRESS, "per_function": {FUNCTION: len(cases)},
        "per_function_addresses": {FUNCTION: ADDRESS}, "cases": cases,
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": report["status"], "cases": len(cases), "report": str(REPORT)}, indent=2))


if __name__ == "__main__":
    main()
