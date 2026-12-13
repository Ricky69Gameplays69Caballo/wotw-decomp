"""Compare the callback-record counted-loop edge against the pristine DOL."""
import hashlib
import json
import random
import sys
from pathlib import Path

from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (
    UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_4, UC_PPC_REG_CTR, UC_PPC_REG_LR,
    UC_PPC_REG_MSR, UC_PPC_REG_PC,
)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STACK, STOP, PowerPCMachine, compile_cpp, load_default_tools

NAME = "FrontendWidgetRecordLoopBackEdgePath"
START = 0x800CFCA0
BACK = 0x800CECDC
EXIT = 0x800CFCA8
SELF = 0x81330000
OUT = 0x81E11000
REPORT = ROOT / "build/research/frontend-widget-record-loop-edge-verification.json"


def main():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text('{"status":"not_verified"}\n', encoding="utf-8")
    dol = Dol(ROOT / "baserom.dol")
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "frontend_record_paths")
    original = PowerPCMachine(dol, {"original_path": (START, None)})
    candidate = PowerPCMachine(dol, {NAME: (0, "gpr")}, elf=elf)
    reached = {"addr": None}

    def stop(cpu, address, _size, _user_data):
        reached["addr"] = address
        cpu.reg_write(UC_PPC_REG_PC, STOP)

    original.cpu.hook_add(UC_HOOK_CODE, stop, begin=BACK, end=BACK)
    original.cpu.hook_add(UC_HOOK_CODE, stop, begin=EXIT, end=EXIT)
    rng = random.Random(0xCFCA0)
    counts = list(range(0, 130)) + [0x7fffffff, 0x80000000, 0xffffffff]
    counts += [rng.getrandbits(32) for _ in range(512)]
    addresses = [0, 0x80000000, 0xffffffd0, 0xffffffff]
    comparisons = 0
    for i, ctr in enumerate(counts):
        address = addresses[i % len(addresses)] if i < len(addresses) else rng.getrandbits(32)
        for machine in (original, candidate):
            for reg in range(32):
                machine.cpu.reg_write(UC_PPC_REG_0 + reg, 0)
            machine.cpu.reg_write(UC_PPC_REG_1, STACK)
            machine.cpu.reg_write(UC_PPC_REG_4, address)
            machine.cpu.reg_write(UC_PPC_REG_CTR, ctr)
            machine.cpu.reg_write(UC_PPC_REG_LR, STOP)
            machine.cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
        reached["addr"] = None
        original.cpu.ctl_flush_tb()
        original.cpu.emu_start(START, STOP, count=16)
        if reached["addr"] is None:
            raise AssertionError((i, ctr, "DOL did not reach loop edge target"))
        original_address = original.cpu.reg_read(UC_PPC_REG_4)
        original_ctr = original.cpu.reg_read(UC_PPC_REG_CTR)
        target = reached["addr"]

        candidate_target = candidate.call(NAME, address, ctr, OUT, OUT + 4)
        candidate_address = candidate.cpu.mem_read(OUT, 4)
        candidate_ctr = candidate.cpu.mem_read(OUT + 4, 4)
        if (int.from_bytes(candidate_address, "big") != original_address or
                int.from_bytes(candidate_ctr, "big") != original_ctr or
                candidate_target != target):
            raise AssertionError((i, hex(ctr), hex(address), hex(target),
                                  original_address, original_ctr,
                                  int.from_bytes(candidate_address, "big"),
                                  int.from_bytes(candidate_ctr, "big"),
                                  candidate_target))
        comparisons += 1

    source_paths = {
        "baserom.dol": ROOT / "baserom.dol",
        "research/frontend_record_paths.cpp": ROOT / "research/frontend_record_paths.cpp",
        "research/frontend_record_paths.ld": ROOT / "research/frontend_record_paths.ld",
        "tools/verify_frontend_record_loop_edge.py": Path(__file__),
    }
    result = {
        "status": "passed", "candidate_symbol": NAME,
        "dol_sha1": dol.sha1,
        "source_sha256": {name: hashlib.sha256(path.read_bytes()).hexdigest()
                           for name, path in source_paths.items()},
        "elf_path": "build/research/frontend_record_paths.elf",
        "elf_sha256": hashlib.sha256(elf.read_bytes()).hexdigest(),
        "start": hex(START), "targets": [hex(BACK), hex(EXIT)],
        "comparisons": comparisons,
        "scope": "pristine-DOL comparison of address update, CTR decrement and branch destination for zero, boundary and randomized 32-bit CTR/address states; does not claim the enclosing 64-record loop or function",
        "compile_commands": commands,
    }
    REPORT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
