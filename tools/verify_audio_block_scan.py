"""Verify the original padded DSP-block scanner against the DOL."""
import hashlib
import json
import random
import os
import subprocess
from pathlib import Path

from dol import Dol
from ppc_harness import ROOT, PowerPCMachine, load_default_tools, STACK, STOP
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3,
                               UC_PPC_REG_13, UC_PPC_REG_LR, UC_PPC_REG_MSR,
                               UC_PPC_REG_PC)

NAME = "func_800C2244"
ADDRESS = 0x800C2244
GLOBAL = 0x80204970
BUFFER0 = 0x81300000
BUFFER1 = 0x81310000
BLOCK = 0x8000
SDA = 0x802613A0
REPORT = ROOT / "build/research/audio-block-scan-verification.json"
SOURCE = ROOT / "research/audio_block_scan_candidates.cpp"
LINKER = ROOT / "research/audio_block_scan_candidate.ld"


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def put_u32(cpu, address, value):
    cpu.mem_write(address, int(value & 0xFFFFFFFF).to_bytes(4, "big"))


def initialize(machine):
    cpu = machine.cpu
    cpu.mem_write(GLOBAL, bytes(0x100))
    put_u32(cpu, GLOBAL + 0xBC, BUFFER0)
    put_u32(cpu, GLOBAL + 0xC0, BUFFER1)
    cpu.mem_write(BUFFER0, bytes(BLOCK))
    cpu.mem_write(BUFFER1, bytes(BLOCK))


def call(machine, dvd_bytes):
    cpu = machine.cpu
    for index in range(32):
        cpu.reg_write(UC_PPC_REG_0 + index, 0)
    cpu.reg_write(UC_PPC_REG_1, STACK)
    cpu.reg_write(UC_PPC_REG_3, dvd_bytes)
    cpu.reg_write(UC_PPC_REG_13, SDA)
    cpu.reg_write(UC_PPC_REG_LR, STOP)
    cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
    cpu.emu_start(machine.symbols[NAME], STOP, count=100000)
    if cpu.reg_read(UC_PPC_REG_PC) != STOP:
        raise AssertionError(f"{NAME} stopped at {cpu.reg_read(UC_PPC_REG_PC):#x}")
    if cpu.reg_read(UC_PPC_REG_1) != STACK or cpu.reg_read(UC_PPC_REG_13) != SDA:
        raise AssertionError("stack or SDA was not preserved")
    if any(cpu.reg_read(UC_PPC_REG_0 + reg) != 0 for reg in range(14, 32)):
        raise AssertionError("callee-saved GPR changed")
    return cpu.reg_read(UC_PPC_REG_3)


def main():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text('{"status":"not_verified","reason":"run in progress or failed"}\n',
                      encoding="utf-8")
    zig, linker = load_default_tools()
    obj = ROOT / "build/research/audio_block_scan_verified.o"
    elf = ROOT / "build/research/audio_block_scan_verified.elf"
    cache = ROOT / "build/audio-block-scan-verifier-cache"
    (cache / "global").mkdir(parents=True, exist_ok=True)
    (cache / "local").mkdir(parents=True, exist_ok=True)
    env = os.environ.copy()
    env["ZIG_GLOBAL_CACHE_DIR"] = str(cache / "global")
    env["ZIG_LOCAL_CACHE_DIR"] = str(cache / "local")
    compile_command = [str(zig), "c++", "-target", "powerpc-freestanding-none", "-O2",
                       "-ffreestanding", "-fno-exceptions", "-fno-rtti", "-fno-stack-protector",
                       "-ffp-contract=off", "-fno-vectorize", "-fno-slp-vectorize", "-fno-pic",
                       "-nostdlib", "-I", str(ROOT / "include"), "-I", str(ROOT), "-c",
                       str(SOURCE), "-o", str(obj)]
    link_command = [str(linker), "-m", "elf32ppc", "-T", str(LINKER), str(obj), "-o", str(elf)]
    subprocess.run(compile_command, cwd=ROOT, env=env, check=True)
    subprocess.run(link_command, cwd=ROOT, check=True)
    dol_path = ROOT / "baserom.dol"
    dol = Dol(dol_path)
    original = PowerPCMachine(dol, {NAME: (ADDRESS, "gpr")})
    candidate = PowerPCMachine(dol, {NAME: (ADDRESS, "gpr")}, elf=elf)
    initialize(original)
    initialize(candidate)
    previous_markers = [[], []]
    buffers = [BUFFER0, BUFFER1]
    cases = 0

    def compare(d0, active_slot, markers, expected, dvd_bytes):
        nonlocal cases
        for slot, old in enumerate(previous_markers):
            if old:
                for machine in (original, candidate):
                    for offset in old:
                        machine.cpu.mem_write(buffers[slot] + offset, b"\0\0")
            previous_markers[slot] = []
        for slot, offset, pair in markers:
            for machine in (original, candidate):
                machine.cpu.mem_write(buffers[slot] + offset, pair)
            previous_markers[slot].append(offset)
        for machine in (original, candidate):
            put_u32(machine.cpu, GLOBAL + 0xD0, d0)
        result_original = call(original, dvd_bytes)
        result_candidate = call(candidate, dvd_bytes)
        if result_original != expected or result_candidate != expected:
            raise AssertionError({"case": cases, "d0": d0, "active_slot": active_slot,
                                  "markers": markers, "original": result_original,
                                  "candidate": result_candidate, "expected": expected})
        cases += 1

    # Exhaust every aligned DSP-frame position in both alternating DMA slots.
    dvd_values = (0, 1, 0x7FFF, 0x8000, 0x12345678)
    for offset in range(BLOCK - 8, 0, -8):
        for slot, d0 in ((0, 1), (1, 0)):
            compare(d0, slot, [(slot, offset, b"\x17\x01")], offset + 8,
                    dvd_values[cases % len(dvd_values)])

    # A higher nonzero frame wins; malformed single-byte markers do not count.
    compare(1, 0, [(0, 0x100, b"\x01\x02"), (0, 0x400, b"\x03\x04")],
            0x408, 0x8000)
    compare(0, 1, [(1, 8, b"\x00\x05")], 0x1234, 0x1234)
    compare(1, 0, [(0, 8, b"\x05\x00")], 0x4567, 0x4567)
    compare(1, 0, [(1, 0x7FF8, b"\x07\x09")], 0x7654, 0x7654)
    compare(0, 1, [], 0x3456, 0x3456)
    rng = random.Random(0xC2244)
    for _ in range(256):
        slot = rng.randrange(2)
        d0 = 1 if slot == 0 else 0
        offset = rng.randrange(1, BLOCK // 8) * 8
        dvd_bytes = rng.randrange(BLOCK + 1)
        compare(d0, slot, [(slot, offset, bytes((rng.randrange(1, 256),
                                                  rng.randrange(1, 256))))],
                offset + 8, dvd_bytes)

    if bytes(original.cpu.mem_read(GLOBAL, 0x100)) != bytes(candidate.cpu.mem_read(GLOBAL, 0x100)):
        raise AssertionError("candidate modified audio globals differently")
    for buffer in buffers:
        if bytes(original.cpu.mem_read(buffer, BLOCK)) != bytes(candidate.cpu.mem_read(buffer, BLOCK)):
            raise AssertionError("candidate modified DMA buffer differently")
    report = {
        "status": "passed", "dol_sha1": dol.sha1,
        "calls_compared": {NAME: cases},
        "per_function_addresses": {NAME: ADDRESS},
        "function": {"name": NAME, "address": ADDRESS, "size": 116},
        "candidate_symbol": NAME,
        "dependencies": [],
        "source_sha256": {
            "baserom.dol": sha(dol_path),
            "research/audio_block_scan_candidates.cpp": sha(SOURCE),
            "research/audio_block_scan_candidate.ld": sha(LINKER),
            "tools/verify_audio_block_scan.py": sha(Path(__file__)),
        },
        "elf_path": "build/research/audio_block_scan_verified.elf",
        "elf_sha256": sha(elf), "compile_commands": [compile_command, link_command],
        "scope": (f"{cases} pristine-DOL whole-function comparisons; exhausts all "
                  "4,095 aligned frame positions in each of the two alternating DMA slots, "
                  "plus precedence, malformed-marker, empty-block and randomized cases. "
                  "Checks preserved DVD byte count, selected-buffer behavior, return values, "
                  "unchanged buffers/globals and ABI state."),
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": "passed", "cases": cases,
                      "report": str(REPORT)}, indent=2))


if __name__ == "__main__":
    main()
