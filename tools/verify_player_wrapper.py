"""Differentially verify a no-argument player wrapper's helper call."""
import hashlib
import json
from pathlib import Path

from build_player_verification import build_player_verification
from dol import Dol
from ppc_harness import ROOT, PowerPCMachine
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_3, UC_PPC_REG_4, UC_PPC_REG_5,
                               UC_PPC_REG_6, UC_PPC_REG_7, UC_PPC_REG_8,
                               UC_PPC_REG_9, UC_PPC_REG_10)

FUNCTION = "func_800BF40C"
ADDRESS = 0x800BF40C
HELPER = 0x800BFF70
REPORT = ROOT / "build/research/player-wrapper-verification.json"


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(json.dumps({"status": "not_verified"}, indent=2) + "\n")
    build_player_verification()
    elf = ROOT / "build/research/player_candidates.elf"
    dol_path = ROOT / "baserom.dol"
    dol = Dol(dol_path)
    original_bytes = dol.read(ADDRESS, 32)
    assert len(original_bytes) == 32
    machines = [PowerPCMachine(dol, {FUNCTION: (ADDRESS, None)}),
                PowerPCMachine(dol, {FUNCTION: (ADDRESS, None)}, elf=elf)]
    calls = [[], []]
    helper_registers = (UC_PPC_REG_3, UC_PPC_REG_4, UC_PPC_REG_5, UC_PPC_REG_6,
                        UC_PPC_REG_7, UC_PPC_REG_8, UC_PPC_REG_9, UC_PPC_REG_10)
    for index, machine in enumerate(machines):
        machine.cpu.mem_write(HELPER, bytes.fromhex("4e800020"))

        def on_call(cpu, address, size, user_data, output=calls[index]):
            if address == HELPER:
                output.append(tuple(cpu.reg_read(reg) for reg in helper_registers))

        machine.cpu.hook_add(UC_HOOK_CODE, on_call)
    for machine in machines:
        machine.call(FUNCTION)
    assert calls[0] == calls[1] and len(calls[0]) == 1, (calls[0], calls[1])
    report = {
        "status": "passed",
        "dol_sha1": hashlib.sha1(dol_path.read_bytes()).hexdigest(),
        "source_sha256": {
            "baserom.dol": sha256(dol_path),
            "research/player_candidates.cpp": sha256(ROOT / "research/player_candidates.cpp"),
            "research/player.ld": sha256(ROOT / "research/player.ld"),
            "tools/build_player_verification.py": sha256(ROOT / "tools/build_player_verification.py"),
            "tools/ppc_harness.py": sha256(ROOT / "tools/ppc_harness.py"),
            "tools/dol.py": sha256(ROOT / "tools/dol.py"),
            "tools/verify_player_wrapper.py": sha256(Path(__file__)),
        },
        "elf_path": "build/research/player_candidates.elf",
        "elf_sha256": sha256(elf),
        "per_function": {FUNCTION: 1},
        "per_function_addresses": {FUNCTION: ADDRESS},
        "callee_address": HELPER,
        "callee_registers": list(calls[0][0]),
        "scope": "pristine DOL wrapper and compiled candidate each call the same helper exactly once with identical GPR3-GPR10 values; helper body is replaced with blr equally in both runs",
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
