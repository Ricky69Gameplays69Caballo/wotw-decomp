"""Verify the state-9 threshold/deactivation branch in CEnvironment's full loop."""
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

NAME, START, SERVICE, CALL_SITE = "Func80031FBCState9DeactivatePath", 0x80031FBC, 0x80030E00, 0x800322C8
ENV, ENV_SIZE, TABLE, STRIDE, COUNT = 0x81300000, 0x60000, 0x22AC, 0x1BB0, 50
REPORT = ROOT / "build/research/environment-state9-deactivate-path-verification.json"

def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def run(machine, entry, states, seed, calls):
    cpu = machine.cpu
    for i in range(32):
        cpu.reg_write(UC_PPC_REG_0 + i, (0x9A000000 | (i << 12) | seed) & 0xFFFFFFFF)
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
        body[off + 0x1BAD] = rng.randrange(256)
    for slot, counter in states:
        off = TABLE + slot * STRIDE
        body[off + 0x1BA4] = 9
        body[off + 0x1BAD] = counter
    cpu.mem_write(ENV, bytes(body))
    calls.clear()
    cpu.reg_write(UC_PPC_REG_3, ENV)
    cpu.ctl_flush_tb()
    cpu.emu_start(entry, STOP, count=50000)
    if cpu.reg_read(UC_PPC_REG_PC) != STOP:
        raise AssertionError("state-9 loop exceeded instruction budget")
    result = (bytes(cpu.mem_read(ENV, ENV_SIZE)),
              tuple(cpu.reg_read(UC_PPC_REG_0 + i) for i in range(14, 32)),
              tuple(cpu.reg_read(UC_PPC_REG_FPR1 + i - 1) for i in range(25, 32)),
              cpu.reg_read(UC_PPC_REG_1))
    return result

def main():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text('{"status":"not_verified","reason":"run in progress or failed"}\n')
    dol = Dol(ROOT / "baserom.dol")
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "environment_state9_path")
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
    boundaries = (0, 1, 0x12, 0x13, 0x14, 0x15, 0x7F, 0xFE, 0xFF)
    for slot in range(COUNT):
        for counter in boundaries:
            cases.append(([(slot, counter)],))
    for slot in (0, 24, 49):
        for counter in range(256):
            cases.append(([(slot, counter)],))
    rng = random.Random(0x322A4)
    for _ in range(512):
        cases.append(([(rng.randrange(COUNT), rng.randrange(256))],))
    for _ in range(64):
        slots = rng.sample(range(COUNT), 8)
        cases.append(([(slot, rng.randrange(256)) for slot in slots],))
    for n, (states,) in enumerate(cases):
        seed = 0x9A000 + n
        expected = run(original, START, states, seed, traces[0])
        actual = run(candidate, candidate.symbols[NAME], states, seed, traces[1])
        expected_calls = [(ENV, slot) for slot, counter in states if ((counter + 1) & 0xFF) == 0x14]
        if traces[0] != expected_calls or traces[1] != expected_calls or actual != expected:
            raise AssertionError(f"case {n}, states {states}: calls={traces}, output mismatch={actual != expected}")

    source, link, verifier = (ROOT / "research/environment_state9_path.cpp",
                              ROOT / "research/environment_state9_path.ld", Path(__file__))
    report = {"status": "passed", "dol_sha1": dol.sha1, "cases": len(cases),
              "scope": "Full pristine-DOL func_80031FBC loop executions with state-9 records, 50 table slots, byte-counter threshold/wrap boundaries, randomized inputs, multi-object threshold calls, complete environment fixture, callee-saved GPR/FPR state, and stack. DeactivateObject body is isolated at its entry; call arguments/order are compared.",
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
