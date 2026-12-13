"""Verify counter, deactivation dispatch, and movement for CEnvironment states 10/11."""
import hashlib
import json
import random
import struct
import sys
from pathlib import Path

from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_4,
                               UC_PPC_REG_FPR1, UC_PPC_REG_LR, UC_PPC_REG_MSR, UC_PPC_REG_PC)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

NAME, START, SERVICE, CALL_SITE = "Func80031FBCState10And11MotionPath", 0x80031FBC, 0x80030E00, 0x8003347C
ENV, ENV_SIZE, TABLE, STRIDE, COUNT = 0x81300000, 0x60000, 0x22AC, 0x1BB0, 50
VERTICAL_STEP, VERTICAL_SCALE = 0x800F380C, 0x800F3810
VERTICAL_BASE, DAMPING = 0x801A5C20, 0x800F37EC
REPORT = ROOT / "build/research/environment-state10-11-motion-path-verification.json"

def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def f32(value):
    return struct.unpack(">I", struct.pack(">f", value))[0]

def run(machine, entry, states, globals_, seed, calls):
    cpu = machine.cpu
    for i in range(32):
        cpu.reg_write(UC_PPC_REG_0 + i, (0xA1000000 | (i << 12) | seed) & 0xFFFFFFFF)
    for i in range(25, 32):
        cpu.reg_write(UC_PPC_REG_FPR1 + i - 1, 0x3FF0000000000000 + i + seed)
    cpu.reg_write(UC_PPC_REG_1, STACK)
    cpu.reg_write(UC_PPC_REG_LR, STOP)
    cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
    rng = random.Random(seed)
    body = bytearray(rng.randbytes(ENV_SIZE))
    for n in range(COUNT):
        off = TABLE + n * STRIDE
        body[off + 0x1BA4] = 0
        body[off + 0x1BAC] = rng.randrange(256)
    for slot, state, counter, values in states:
        off = TABLE + slot * STRIDE
        body[off + 0x1BA4] = state
        body[off + 0x1BAC] = counter
        for field, value in zip((0x1B60, 0x1B64, 0x1B68, 0x1B6C, 0x1B70, 0x1B74), values):
            body[off + field:off + field + 4] = struct.pack(">f", value)
    cpu.mem_write(ENV, bytes(body))
    cpu.mem_write(VERTICAL_STEP, struct.pack(">I", f32(globals_[0])))
    cpu.mem_write(VERTICAL_SCALE, struct.pack(">I", f32(globals_[1])))
    cpu.mem_write(VERTICAL_BASE, struct.pack(">I", f32(globals_[2])))
    cpu.mem_write(DAMPING, struct.pack(">I", f32(globals_[3])))
    calls.clear()
    cpu.reg_write(UC_PPC_REG_3, ENV)
    cpu.ctl_flush_tb()
    cpu.emu_start(entry, STOP, count=50000)
    if cpu.reg_read(UC_PPC_REG_PC) != STOP:
        raise AssertionError("state-10/11 loop exceeded instruction budget")
    return (bytes(cpu.mem_read(ENV, ENV_SIZE)),
            tuple(cpu.reg_read(UC_PPC_REG_0 + i) for i in range(14, 32)),
            tuple(cpu.reg_read(UC_PPC_REG_FPR1 + i - 1) for i in range(25, 32)),
            cpu.reg_read(UC_PPC_REG_1))

def main():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text('{"status":"not_verified","reason":"run in progress or failed"}\n')
    dol = Dol(ROOT / "baserom.dol")
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "environment_state10_11_path")
    original = PowerPCMachine(dol, {"original": (START, None)})
    candidate = PowerPCMachine(dol, {NAME: (0, None)}, elf=elf)
    traces = [[], []]
    def original_service(cpu, address, size, data):
        traces[0].append((cpu.reg_read(UC_PPC_REG_3), cpu.reg_read(UC_PPC_REG_4)))
        cpu.reg_write(UC_PPC_REG_PC, CALL_SITE + 4)
    def candidate_service(cpu, address, size, data):
        traces[1].append((cpu.reg_read(UC_PPC_REG_3), cpu.reg_read(UC_PPC_REG_4)))
        cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))
    original.cpu.hook_add(UC_HOOK_CODE, original_service, begin=CALL_SITE, end=CALL_SITE)
    candidate.cpu.hook_add(UC_HOOK_CODE, candidate_service, begin=SERVICE, end=SERVICE)

    counters = (0, 1, 2, 3, 4, 5, 0x7F, 0xFE, 0xFF)
    motion_values = ((0.0, 0.0, -0.0, 10.0, -2.0, 3.5),
                     (1.0, 0.25, -1.5, -4.0, 2.0, 8.0),
                     (-2.0, -0.5, 3.0, 0.0, 0.0, -9.0),
                     (0.125, 1.0, -0.125, 4.0, -3.0, 2.0))
    globals_cases = ((0.25, 1.0, -1.0, 0.9), (1.0, 0.5, -2.0, 0.5),
                     (-0.25, 2.0, 0.0, 1.25), (2.0, 1.5, -0.5, 0.0))
    cases = []
    for slot in range(COUNT):
        for state in (10, 11):
            for counter in counters:
                cases.append(([(slot, state, counter, motion_values[(slot + counter) % len(motion_values)])],
                              globals_cases[(slot + counter) % len(globals_cases)]))
    rng = random.Random(0x3344C)
    for _ in range(512):
        slot, state, counter = rng.randrange(COUNT), rng.choice((10, 11)), rng.randrange(256)
        values = tuple(rng.choice((-8.0, -2.0, -0.5, 0.0, 0.25, 1.0, 7.0)) for _ in range(6))
        globals_ = tuple(rng.choice((-2.0, -0.25, 0.0, 0.125, 0.5, 1.0, 2.0)) for _ in range(4))
        cases.append(([(slot, state, counter, values)], globals_))
    for _ in range(80):
        slots = rng.sample(range(COUNT), 8)
        states = [(slot, rng.choice((10, 11)), rng.randrange(256),
                   tuple(rng.choice((-5.0, -1.0, 0.0, 0.5, 3.0)) for _ in range(6)))
                  for slot in slots]
        globals_ = tuple(rng.choice((-1.0, -0.5, 0.0, 0.2, 0.75, 1.0)) for _ in range(4))
        cases.append((states, globals_))

    for n, (states, globals_) in enumerate(cases):
        seed = 0xA1000 + n
        expected = run(original, START, states, globals_, seed, traces[0])
        actual = run(candidate, candidate.symbols[NAME], states, globals_, seed, traces[1])
        expected_calls = [(ENV, slot) for slot, state, counter, _ in states
                          if counter <= 2]
        if traces[0] != expected_calls or traces[1] != expected_calls or actual != expected:
            raise AssertionError(f"case {n}, states {[(s, st, c) for s, st, c, _ in states]}: calls={traces}, output mismatch={actual != expected}")

    source, link, verifier = (ROOT / "research/environment_state10_11_path.cpp",
                              ROOT / "research/environment_state10_11_path.ld", Path(__file__))
    report = {"status": "passed", "dol_sha1": dol.sha1, "cases": len(cases),
              "scope": "Full pristine-DOL func_80031FBC loop executions for states 10 and 11 across all table slots; counter floor/deactivation, state-10 motion and vertical clamp, state-11 no-motion path, deterministic/random/multi-object cases, full environment fixture, preserved GPR/FPR state, and stack. DeactivateObject is isolated at its entry; its internal effects are outside this path segment.",
              "candidate_symbol": NAME, "isolated_dependency": "DeactivateObject__12CEnvironmentUc at 0x80030E00",
              "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
                                str(source.relative_to(ROOT)): sha(source),
                                str(link.relative_to(ROOT)): sha(link),
                                str(verifier.relative_to(ROOT)): sha(verifier)},
              "elf_path": str(elf.relative_to(ROOT)), "elf_sha256": sha(elf),
              "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({"status": "passed", "cases": len(cases), "report": str(REPORT)}, indent=2))

if __name__ == "__main__":
    main()
