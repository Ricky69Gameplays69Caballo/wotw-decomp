"""Verify the false-bomb-classifier path for state 5 in CEnvironment processing."""
import hashlib
import json
import random
from pathlib import Path

from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_4,
                               UC_PPC_REG_FPR1, UC_PPC_REG_LR, UC_PPC_REG_MSR, UC_PPC_REG_PC)

from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

NAME, START = "Func80031FBCState5NonBombPath", 0x80031FBC
SERVICE, CALL_SITE = 0x80031F18, 0x800325BC
ENV, ENV_SIZE, TABLE, STRIDE, COUNT = 0x81300000, 0x60000, 0x22AC, 0x1BB0, 50
REPORT = ROOT / "build/research/environment-state5-nonbomb-path-verification.json"

def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def run(machine, entry, active_slots, seed, calls):
    cpu = machine.cpu
    for i in range(32):
        cpu.reg_write(UC_PPC_REG_0 + i, (0xA5000000 | (i << 12) | seed) & 0xFFFFFFFF)
    for i in range(25, 32):
        cpu.reg_write(UC_PPC_REG_FPR1 + i - 1, 0x3FF0000000000000 + i + seed)
    cpu.reg_write(UC_PPC_REG_1, STACK)
    cpu.reg_write(UC_PPC_REG_LR, STOP)
    cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
    rng = random.Random(seed)
    body = bytearray(rng.randbytes(ENV_SIZE))
    active = set(active_slots)
    for slot in range(COUNT):
        body[TABLE + slot * STRIDE + 0x1BA4] = 5 if slot in active else 0
    cpu.mem_write(ENV, bytes(body))
    calls.clear()
    cpu.reg_write(UC_PPC_REG_3, ENV)
    cpu.ctl_flush_tb()
    cpu.emu_start(entry, STOP, count=50000)
    if cpu.reg_read(UC_PPC_REG_PC) != STOP:
        raise AssertionError("state-5 path exceeded instruction budget")
    return (bytes(cpu.mem_read(ENV, ENV_SIZE)),
            tuple(cpu.reg_read(UC_PPC_REG_0 + i) for i in range(14, 32)),
            tuple(cpu.reg_read(UC_PPC_REG_FPR1 + i - 1) for i in range(25, 32)),
            cpu.reg_read(UC_PPC_REG_1))

def main():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text('{"status":"not_verified","reason":"run in progress or failed"}\n')
    dol = Dol(ROOT / "baserom.dol")
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "environment_state5_nonbomb_path")
    original = PowerPCMachine(dol, {"original": (START, None)})
    candidate = PowerPCMachine(dol, {NAME: (0, None)}, elf=elf)
    traces = [[], []]
    def original_classifier(cpu, address, size, data):
        traces[0].append((cpu.reg_read(UC_PPC_REG_3), cpu.reg_read(UC_PPC_REG_4)))
        cpu.reg_write(UC_PPC_REG_3, 0)
        cpu.reg_write(UC_PPC_REG_PC, CALL_SITE + 4)
    def candidate_classifier(cpu, address, size, data):
        traces[1].append((cpu.reg_read(UC_PPC_REG_3), cpu.reg_read(UC_PPC_REG_4)))
        cpu.reg_write(UC_PPC_REG_3, 0)
        cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))
    original.cpu.hook_add(UC_HOOK_CODE, original_classifier, begin=CALL_SITE, end=CALL_SITE)
    candidate.cpu.hook_add(UC_HOOK_CODE, candidate_classifier, begin=SERVICE, end=SERVICE)

    cases = [set(), *({slot} for slot in range(COUNT)), set(range(COUNT))]
    for start in range(COUNT):
        cases.append({start, (start + 1) % COUNT, (start + 24) % COUNT, (start + 49) % COUNT})
    rng = random.Random(0x325BC)
    for _ in range(512):
        cases.append(set(rng.sample(range(COUNT), rng.randrange(1, 20))))
    for n, active_slots in enumerate(cases):
        seed = 0xA5000 + n
        expected = run(original, START, active_slots, seed, traces[0])
        actual = run(candidate, candidate.symbols[NAME], active_slots, seed, traces[1])
        expected_calls = [(ENV, ENV + TABLE + slot * STRIDE) for slot in sorted(active_slots)]
        if traces[0] != expected_calls or traces[1] != expected_calls or actual != expected:
            raise AssertionError(f"case {n}, active slots {sorted(active_slots)}: traces={traces}, output mismatch={actual != expected}")

    source, link, verifier = (ROOT / "research/environment_state5_nonbomb_path.cpp",
                              ROOT / "research/environment_state5_nonbomb_path.ld", Path(__file__))
    report = {"status": "passed", "dol_sha1": dol.sha1, "cases": len(cases),
              "scope": "Full pristine-DOL func_80031FBC loop for state-5 objects when IsObjectABomb returns false; all 50 object slots, empty/all-active and randomized multi-object cases; exact predicate arguments/order, full environment fixture, preserved GPR/FPR state, and stack. Bomb classifier is intercepted with false result; only this result path is claimed.",
              "candidate_symbol": NAME, "isolated_dependency": "IsObjectABomb__12CEnvironmentP6OBJECT at 0x80031F18 (forced false)",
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
