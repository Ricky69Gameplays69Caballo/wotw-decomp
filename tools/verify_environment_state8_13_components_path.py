"""Verify timed six-array component updates for CEnvironment states 8 and 13."""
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

NAME, START, SERVICE, CALL_SITE = "Func80031FBCState8And13ComponentsPath", 0x80031FBC, 0x80030E00, 0x8003347C
ENV, ENV_SIZE, TABLE, STRIDE, COUNT = 0x81300000, 0x60000, 0x22AC, 0x1BB0, 50
SUBOBJECT_BASE = 0x81460000
COMPONENT_DELTA, COMPONENT_LIMIT = 0x801A5C20, 0x800F37E8
REPORT = ROOT / "build/research/environment-state8-13-components-path-verification.json"

def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def run(machine, entry, states, delta, limit, seed, calls):
    cpu = machine.cpu
    for i in range(32):
        cpu.reg_write(UC_PPC_REG_0 + i, (0xA8000000 | (i << 12) | seed) & 0xFFFFFFFF)
    for i in range(25, 32):
        cpu.reg_write(UC_PPC_REG_FPR1 + i - 1, 0x3FF0000000000000 + i + seed)
    cpu.reg_write(UC_PPC_REG_1, STACK)
    cpu.reg_write(UC_PPC_REG_LR, STOP)
    cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
    rng = random.Random(seed)
    body = bytearray(rng.randbytes(ENV_SIZE))
    subobjects = bytearray(0x100 * COUNT)
    for n in range(COUNT):
        off = TABLE + n * STRIDE
        body[off + 0x1BA4] = 0
        body[off + 0x1BAC] = rng.randrange(256)
    values = (-8.0, -3.0, -1.0, -0.25, 0.0, 0.125, 0.5, 1.0, 2.0, 4.0, 12.0)
    for slot, state, timer, count in states:
        off = TABLE + slot * STRIDE
        ptr = SUBOBJECT_BASE + slot * 0x100
        body[off + 0x1BA4] = state
        body[off + 0x1BAC] = timer
        body[off + 0x1B94:off + 0x1B98] = struct.pack(">I", ptr)
        suboff = slot * 0x100
        subobjects[suboff + 0x80] = count if state == 8 else (count + 1) % 13
        subobjects[suboff + 0x81] = count if state == 13 else (count + 2) % 13
        for comp in range(12):
            base = off
            for field in (0x1920, 0x1924, 0x1928, 0x19B0, 0x19B4, 0x19B8,
                          0x1A40, 0x1A48, 0x1AD0, 0x1AD8):
                value = values[(seed + slot * 3 + comp * 5 + field) % len(values)]
                at = base + field + comp * 12
                body[at:at + 4] = struct.pack(">f", value)
    cpu.mem_write(ENV, bytes(body))
    cpu.mem_write(SUBOBJECT_BASE, bytes(subobjects))
    cpu.mem_write(COMPONENT_DELTA, struct.pack(">f", delta))
    cpu.mem_write(COMPONENT_LIMIT, struct.pack(">f", limit))
    calls.clear()
    cpu.reg_write(UC_PPC_REG_3, ENV)
    cpu.ctl_flush_tb()
    cpu.emu_start(entry, STOP, count=50000)
    if cpu.reg_read(UC_PPC_REG_PC) != STOP:
        raise AssertionError("state-8/13 loop exceeded instruction budget")
    return (bytes(cpu.mem_read(ENV, ENV_SIZE)),
            tuple(cpu.reg_read(UC_PPC_REG_0 + i) for i in range(14, 32)),
            tuple(cpu.reg_read(UC_PPC_REG_FPR1 + i - 1) for i in range(25, 32)),
            cpu.reg_read(UC_PPC_REG_1))

def main():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text('{"status":"not_verified","reason":"run in progress or failed"}\n')
    dol = Dol(ROOT / "baserom.dol")
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "environment_state8_13_path")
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

    cases = []
    for slot in range(COUNT):
        for state in (8, 13):
            for timer in (0, 1, 3, 4, 5, 6, 9, 0xFF):
                for count in (0, 1, 4, 8, 12):
                    cases.append(([(slot, state, timer, count)], 0.125, -1.0))
    rng = random.Random(0x3333C)
    for _ in range(512):
        slot, state, timer, count = rng.randrange(COUNT), rng.choice((8, 13)), rng.randrange(256), rng.randrange(13)
        delta, limit = rng.choice((-2.0, -0.25, 0.0, 0.125, 0.5, 2.0)), rng.choice((-3.0, -1.0, 0.0, 0.5, 4.0))
        cases.append(([(slot, state, timer, count)], delta, limit))
    for _ in range(64):
        states = [(slot, rng.choice((8, 13)), rng.randrange(256), rng.randrange(13))
                  for slot in rng.sample(range(COUNT), 8)]
        cases.append((states, rng.choice((-1.0, -0.125, 0.0, 0.2, 1.0)),
                      rng.choice((-2.0, -0.5, 0.0, 0.25, 3.0))))

    for n, (states, delta, limit) in enumerate(cases):
        seed = 0xA8000 + n
        expected = run(original, START, states, delta, limit, seed, traces[0])
        actual = run(candidate, candidate.symbols[NAME], states, delta, limit, seed, traces[1])
        expected_calls = [(ENV, slot) for slot, state, timer, _ in sorted(states) if timer <= 4]
        if traces[0] != expected_calls or traces[1] != expected_calls or actual != expected:
            raise AssertionError(f"case {n}, states {[(s, st, t, c) for s, st, t, c in states]}: calls={traces}, output mismatch={actual != expected}")

    source, link, verifier = (ROOT / "research/environment_state8_13_path.cpp",
                              ROOT / "research/environment_state8_13_path.ld", Path(__file__))
    report = {"status": "passed", "dol_sha1": dol.sha1, "cases": len(cases),
              "scope": "Full pristine-DOL func_80031FBC loop executions for states 8 and 13 across 50 slots; timer expiration, component counts 0-12, count-offset selection, six component arrays, lower clamp, deterministic/random/multi-object cases, complete environment fixture, preserved GPR/FPR state, and stack. DeactivateObject is isolated at entry; its internal effects are outside this path segment.",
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
