"""Differentially verify the whole original routine func_800C2EE8 (path normalizer) against the pristine DOL.

Only func_80082BC4 (0x80082BC4, final call) is intercepted: its three arguments and the NUL-terminated string in the buffer it receives are
recorded and a scripted value returned. strcpy (0x80082AD4), func_80082B58 and the already-verified func_800C9350 run as the real DOL code in
both runs; the bl sites are decoded and asserted. Random paths up to 100 bytes (including ':', ';', backslash, lowercase and bytes >= 0x80).
"""
import hashlib
import json
import random
import struct
import sys
from pathlib import Path

from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_4, UC_PPC_REG_5, UC_PPC_REG_LR,
    UC_PPC_REG_MSR, UC_PPC_REG_PC)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

NAME = "func_800C2EE8"
START = 0x800C2EE8
SITES = {0x800C2F08: 0x800C9350, 0x800C2F24: 0x80082AD4, 0x800C2F2C: 0x80082B58, 0x800C2F90: 0x800C9350, 0x800C2FA0: 0x80082BC4}
FINAL = 0x80082BC4
PATH = 0x80400000
REPORT = ROOT / "build/research/whole-routine-func-800c2ee8-verification.json"


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def branch_target(dol, address):
    word = struct.unpack(">I", dol.read(address, 4))[0]
    if (word >> 26) != 18 or (word & 3) != 1:
        raise AssertionError(f"not a bl at {address:#x}")
    offset = word & 0x03FFFFFC
    if offset & 0x02000000:
        offset -= 0x04000000
    return (address + offset) & 0xFFFFFFFF


def main():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text('{"status":"not_verified"}\n', encoding="utf-8")
    dol = Dol(ROOT / "baserom.dol")
    for site, target in SITES.items():
        if branch_target(dol, site) != target:
            raise AssertionError({"call target": hex(site), "decoded": hex(branch_target(dol, site))})
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "whole_routine_candidates")
    original = PowerPCMachine(dol, {"original": (START, "gpr")})
    candidate = PowerPCMachine(dol, {NAME: (0, None)}, elf=elf)
    state = {"events": []}

    def hook(cpu, address, size, data):
        if address == FINAL:
            pointer = cpu.reg_read(UC_PPC_REG_4)
            text = bytearray()
            while len(text) < 200:
                byte = cpu.mem_read(pointer + len(text), 1)[0]
                if byte == 0:
                    break
                text.append(byte)
            state["events"].append((cpu.reg_read(UC_PPC_REG_3), bytes(text), cpu.reg_read(UC_PPC_REG_5)))
            cpu.reg_write(UC_PPC_REG_3, 0x1234)
            cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))

    for machine in (original, candidate):
        machine.cpu.hook_add(UC_HOOK_CODE, hook)

    rng = random.Random(0xC2EE8)
    alphabet = [ord(c) for c in "abcxyzABCXYZ019 _-.:;\\/"] + [0x01, 0x1F, 0x60, 0x7B, 0x7F, 0x80, 0xE1, 0xFF]
    cases = [rng.getrandbits(32) for _ in range(256)]

    def run(machine, start, seed):
        local = random.Random(seed)
        cpu = machine.cpu
        for i in range(32):
            cpu.reg_write(UC_PPC_REG_0 + i, 0)
        length = local.choice([0, 1, 2, 5, 17, 60, 100])
        text = bytes(local.choice(alphabet) if local.random() < 0.9 else local.randrange(1, 256) for _ in range(length)) + b"\0"
        cpu.mem_write(PATH, text)
        state["events"] = []
        destination, count = local.getrandbits(32), local.getrandbits(32)
        cpu.reg_write(UC_PPC_REG_3, PATH)
        cpu.reg_write(UC_PPC_REG_4, destination)
        cpu.reg_write(UC_PPC_REG_5, count)
        cpu.reg_write(UC_PPC_REG_1, STACK)
        cpu.reg_write(UC_PPC_REG_LR, STOP)
        cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
        cpu.ctl_flush_tb()
        cpu.emu_start(start, STOP, count=500000)
        if cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"reason": "did not return"})
        return cpu.reg_read(UC_PPC_REG_3), list(state["events"]), bytes(cpu.mem_read(PATH, 128))

    for index_case, seed in enumerate(cases):
        expected = run(original, START, seed)
        actual = run(candidate, candidate.symbols[NAME], seed)
        if actual != expected:
            raise AssertionError({"case": index_case, "seed": seed, "expected": expected, "actual": actual})

    source = ROOT / "research/whole_routine_candidates.cpp"
    linker_script = ROOT / "research/whole_routine_candidates.ld"
    report = {"status": "passed", "calls_compared": {NAME: len(cases)}, "dol_sha1": dol.sha1,
        "address": hex(START), "routes": ["return via LR"],
        "scope": "Whole-routine differential check of func_800C2EE8: 256 random paths (up to 100 bytes). Only func_80082BC4 is intercepted (arguments and the buffer string recorded); strcpy, func_80082B58 and func_800C9350 run as real DOL code. Return value, recorded call and the source path bytes are compared.",
        "dependencies": [
            {"name": "func_800C9350", "address": "0x800c9350", "treatment": "verified; real DOL code; bl sites decoded"},
            {"name": "strcpy", "address": "0x80082ad4", "treatment": "SDK/runtime; real DOL code; bl site decoded"},
            {"name": "func_80082B58", "address": "0x80082b58", "treatment": "real DOL code; bl site decoded"},
            {"name": "func_80082BC4", "address": hex(FINAL), "treatment": "intercepted; arguments and buffer string recorded; scripted return"}],
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/whole_routine_candidates.cpp": sha(source),
            "research/whole_routine_candidates.ld": sha(linker_script),
            "tools/verify_whole_routine_func_800c2ee8.py": sha(Path(__file__))},
        "elf_path": "build/research/whole_routine_candidates.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL func_800C2EE8 whole-routine comparisons")


if __name__ == "__main__":
    main()
