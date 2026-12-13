"""Compare the state-dependent first input-mask segment with pristine DOL code."""
import hashlib
import json
import random
import struct
import subprocess
from pathlib import Path

from dol import Dol
from ppc_harness import ROOT, PowerPCMachine, load_default_tools, STOP, STACK
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_4,
                               UC_PPC_REG_23, UC_PPC_REG_24, UC_PPC_REG_31,
                               UC_PPC_REG_LR, UC_PPC_REG_MSR, UC_PPC_REG_PC)

NAME = "FilterInvalidInputsStateMaskPath"
START, END = 0x80038258, 0x8003831C
SELF, OWNER = 0x81330000, 0x81340000
REPORT = ROOT / "build/research/player-input-path-verification.json"


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def build():
    zig, linker = load_default_tools()
    out = ROOT / "build/research"
    source = ROOT / "research/player_input_candidates.cpp"
    script = ROOT / "research/player_input_candidates.ld"
    obj, elf = out / "player_input_candidates.o", out / "player_input_candidates.elf"
    cc = [str(zig), "c++", "-target", "powerpc-freestanding-none", "-O2",
          "-ffreestanding", "-fno-exceptions", "-fno-rtti", "-fno-stack-protector",
          "-ffp-contract=off", "-fno-vectorize", "-fno-slp-vectorize", "-fno-pic",
          "-nostdlib", "-I", str(ROOT / "include"), "-I", str(ROOT), "-c", str(source), "-o", str(obj)]
    ld = [str(linker), "-m", "elf32ppc", "-T", str(script), str(obj), "-o", str(elf)]
    env = __import__("os").environ.copy()
    for key, directory in (("ZIG_GLOBAL_CACHE_DIR", "player-input-zig-global-cache"),
                           ("ZIG_LOCAL_CACHE_DIR", "player-input-zig-local-cache")):
        cache = ROOT / "build" / directory
        cache.mkdir(parents=True, exist_ok=True)
        env[key] = str(cache)
    subprocess.run(cc, cwd=ROOT, env=env, check=True)
    subprocess.run(ld, cwd=ROOT, check=True)
    return source, script, obj, elf, cc, ld


def init_original(machine, state, high, low, flag):
    cpu = machine.cpu
    for register in range(32):
        from unicorn.ppc_const import UC_PPC_REG_0
        cpu.reg_write(UC_PPC_REG_0 + register, 0)
    cpu.reg_write(UC_PPC_REG_1, STACK)
    cpu.reg_write(UC_PPC_REG_LR, STOP)
    cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
    cpu.reg_write(UC_PPC_REG_31, SELF)
    cpu.reg_write(UC_PPC_REG_23, high)
    cpu.reg_write(UC_PPC_REG_24, low)
    cpu.mem_write(SELF + 0x7E04, bytes((state,)))
    cpu.mem_write(SELF + 0x834, struct.pack(">I", OWNER))
    cpu.mem_write(OWNER + 0x87B4, struct.pack(">I", flag))
    cpu.ctl_flush_tb()
    cpu.emu_start(START, STOP, count=1000)
    if cpu.reg_read(UC_PPC_REG_PC) != END:
        raise AssertionError(f"original stopped at {cpu.reg_read(UC_PPC_REG_PC):#x}")
    return (cpu.reg_read(UC_PPC_REG_23), cpu.reg_read(UC_PPC_REG_24),
            bytes(cpu.mem_read(OWNER + 0x87B4, 4)))


def main():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text('{"status":"not_verified","reason":"run in progress or failed"}\n', encoding="utf-8")
    source, script, obj, elf, cc, ld = build()
    dol_path = ROOT / "baserom.dol"
    dol = Dol(dol_path)
    funcs = {NAME: (0, "gpr")}
    original = PowerPCMachine(dol, {"original_prefix": (START, None)})
    candidate = PowerPCMachine(dol, funcs, elf=elf)
    def stop_at_end(uc, pc, size, user):
        if pc == END:
            uc.emu_stop()
    original.cpu.hook_add(UC_HOOK_CODE, stop_at_end)
    rng = random.Random(0x38258)
    vectors = [(high, low) for high, low in (
        (0, 0), (0x100, 0), (0x200, 0), (0x300, 0), (0, 0x100),
        (0, 0x200), (0, 0x300), (0xFFFFFFFF, 0xFFFFFFFF),
        (0xA5A5A5A5, 0x5A5A5A5A))]
    vectors.extend((rng.getrandbits(32), rng.getrandbits(32)) for _ in range(7))
    cases = 0
    for state in range(256):
        for high, low in vectors:
            initial_flag = (state * 13 + (high ^ low)) & 0xFFFFFFFF
            expected = init_original(original, state, high, low, initial_flag)
            candidate.cpu.mem_write(SELF + 0x7E04, bytes((state,)))
            candidate.cpu.mem_write(SELF + 0x834, struct.pack(">I", OWNER))
            candidate.cpu.mem_write(OWNER + 0x87B4, struct.pack(">I", initial_flag))
            result = candidate.call(NAME, SELF, 0, high, low)
            actual = (candidate.cpu.reg_read(UC_PPC_REG_3),
                      candidate.cpu.reg_read(UC_PPC_REG_4),
                      bytes(candidate.cpu.mem_read(OWNER + 0x87B4, 4)))
            expected_words = (expected[0], expected[1])
            if actual != (*expected_words, expected[2]):
                raise AssertionError({"state": state, "high": hex(high), "low": hex(low),
                                      "expected": expected_words + (expected[2].hex(),),
                                      "actual": actual[:2] + (actual[2].hex(),)})
            if candidate.cpu.reg_read(UC_PPC_REG_1) != STACK:
                raise AssertionError("candidate stack pointer not restored")
            cases += 1
    report = {
        "status": "passed", "dol_sha1": dol.sha1,
        "source_sha256": {"baserom.dol": sha(dol_path),
                          "research/player_input_candidates.cpp": sha(source),
                          "research/player_input_candidates.ld": sha(script),
                          "tools/verify_player_input_path.py": sha(Path(__file__))},
        "elf_path": "build/research/player_input_candidates.elf", "elf_sha256": sha(elf),
        "object_path": "build/research/player_input_candidates.o", "object_sha256": sha(obj),
        "compile_command": cc, "link_command": ld,
        "per_function": {NAME: cases},
        "scope": "4,096 pristine-DOL comparisons across every state byte, nine button-edge masks, and seven deterministic random 64-bit input pairs. The segment covers special-state bit filtering and first/second action-edge side effects through 0x8003831C. It compares returned high/low words and the owner flag word. The remainder of FilterInvalidInputs stays original assembly and receives no function or byte inventory credit."
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": report["status"], "cases": cases, "report": str(REPORT)}, indent=2))


if __name__ == "__main__":
    main()
