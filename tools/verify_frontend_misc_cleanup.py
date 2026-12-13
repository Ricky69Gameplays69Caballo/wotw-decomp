"""Verify the readable func_800CFD58 frontend cleanup routine."""
import hashlib
import json
import random
import struct
import sys
from pathlib import Path

from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_13,
                               UC_PPC_REG_LR, UC_PPC_REG_MSR, UC_PPC_REG_PC,
                               UC_PPC_REG_CR, UC_PPC_REG_XER, UC_PPC_REG_FPR0)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

ENTRY, SYMBOL = 0x800CFD58, "func_800CFD58"
SDA_BASE = 0x802613A0
HEAD = SDA_BASE - 0x74F8
NODE_BASE = 0x81610000
SAVED_CONTEXT = 0x81618000
BEGIN, DISPOSE, END = 0x8008B060, 0x800CEAE8, 0x8008B088
FUNCTIONS = {SYMBOL: (ENTRY, None)}


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def run():
    report_path = ROOT / "build/research/frontend-misc-cleanup-verification.json"
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(json.dumps({"status": "not_verified"}, indent=2) + "\n")
    dol = Dol(ROOT / "baserom.dol")
    zig, linker = load_default_tools()
    elf, _ = compile_cpp(zig, linker, "frontend_misc_candidates")
    original = PowerPCMachine(dol, FUNCTIONS)
    candidate = PowerPCMachine(dol, FUNCTIONS, elf=elf)
    machines = (original, candidate)
    calls = {m: [] for m in machines}
    for machine in machines:
        def intercept(cpu, address, size, data, target=machine):
            if address == BEGIN:
                calls[target].append(("begin", 0))
                cpu.reg_write(UC_PPC_REG_0 + 3, SAVED_CONTEXT)
            elif address == DISPOSE:
                calls[target].append(("dispose", cpu.reg_read(UC_PPC_REG_0 + 3)))
            elif address == END:
                calls[target].append(("end", cpu.reg_read(UC_PPC_REG_0 + 3)))
            cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))
        for helper in (BEGIN, DISPOSE, END):
            machine.cpu.hook_add(UC_HOOK_CODE, intercept, begin=helper, end=helper)

    rng = random.Random(0xCFD58)
    counts = (0, 1, 2, 7, 16, 3, 10, 5)
    details = []
    for index, count in enumerate(counts):
        memory_size = max(0x200, count * 0x20 + 0x40)
        node_bytes = bytearray(memory_size)
        resources = []
        for node_index in range(count):
            address = NODE_BASE + node_index * 0x20
            next_address = address + 0x20 if node_index + 1 < count else 0
            resource = 0x81700000 + rng.randrange(1, 0x10000) * 4
            resources.append(resource)
            struct.pack_into(">III", node_bytes, node_index * 0x20,
                             next_address, rng.getrandbits(32), resource)
        initial_gprs = [rng.getrandbits(32) for _ in range(32)]
        initial_fprs = [rng.getrandbits(64) for _ in range(32)]
        for machine in machines:
            cpu = machine.cpu
            cpu.mem_write(NODE_BASE, bytes(node_bytes))
            cpu.mem_write(HEAD, struct.pack(">I", NODE_BASE if count else 0))
            for register in range(32):
                cpu.reg_write(UC_PPC_REG_0 + register, initial_gprs[register])
                cpu.reg_write(UC_PPC_REG_FPR0 + register, initial_fprs[register])
            cpu.reg_write(UC_PPC_REG_1, STACK)
            cpu.reg_write(UC_PPC_REG_13, SDA_BASE)
            cpu.reg_write(UC_PPC_REG_LR, STOP)
            cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
            cpu.reg_write(UC_PPC_REG_CR, 0x13579BDF)
            cpu.reg_write(UC_PPC_REG_XER, 0x10203040)
            calls[machine].clear()

        original.cpu.emu_start(ENTRY, STOP, count=10000)
        candidate.cpu.emu_start(candidate.symbols[SYMBOL], STOP, count=10000)
        expected_calls = [("begin", 0), *(('dispose', value) for value in resources), ("end", SAVED_CONTEXT)]
        if calls[original] != expected_calls or calls[candidate] != expected_calls:
            raise AssertionError({"case": index, "expected": expected_calls,
                                  "original": calls[original], "candidate": calls[candidate]})
        if original.cpu.mem_read(HEAD, 4) != bytes(4) or candidate.cpu.mem_read(HEAD, 4) != bytes(4):
            raise AssertionError({"case": index, "head": "not cleared"})
        if original.cpu.mem_read(NODE_BASE, memory_size) != candidate.cpu.mem_read(NODE_BASE, memory_size):
            raise AssertionError({"case": index, "nodes": "memory mismatch"})
        for machine in machines:
            if machine.cpu.reg_read(UC_PPC_REG_PC) != STOP:
                raise AssertionError({"case": index, "side": "candidate" if machine is candidate else "original", "pc": hex(machine.cpu.reg_read(UC_PPC_REG_PC))})
        for register in (UC_PPC_REG_1, UC_PPC_REG_13, UC_PPC_REG_LR,
                         UC_PPC_REG_CR, UC_PPC_REG_XER,
                         *(UC_PPC_REG_0 + i for i in range(14, 32))):
            a, b = original.cpu.reg_read(register), candidate.cpu.reg_read(register)
            if a != b:
                raise AssertionError({"case": index, "register": register, "original": hex(a), "candidate": hex(b)})
        for fpr in range(32):
            a = original.cpu.reg_read(UC_PPC_REG_FPR0 + fpr)
            b = candidate.cpu.reg_read(UC_PPC_REG_FPR0 + fpr)
            if a != b:
                raise AssertionError({"case": index, "fpr": fpr})
        details.append({"case": index, "list_count": count, "disposed_resources": len(resources),
                        "call_order": [name for name, _ in calls[original]],
                        "head_cleared": True})

    inputs = ["research/frontend_misc_candidates.cpp", "research/frontend_misc_candidates.ld",
              "tools/verify_frontend_misc_cleanup.py", "tools/ppc_harness.py",
              "tools/dol.py", "tools/local/research-config.json", "baserom.dol"]
    report = {"status": "passed", "dol_sha1": dol.sha1, "cases": len(details),
              "calls_compared": {SYMBOL: len(details)},
              "per_function_addresses": {SYMBOL: ENTRY}, "cases_detail": details,
              "dependencies": ["func_8008B060", "func_800CEAE8", "func_8008B088"],
              "scope": "Compares the complete func_800CFD58 body for empty and populated linked lists: save/restore dependency order and arguments, every payload disposal call, head clear, list memory, stack, ABI-preserved GPRs, and FPR state. The three dependency bodies are intercepted at their entries.",
              "source_sha256": {p: sha(ROOT / p) for p in inputs},
              "elf_path": "build/research/frontend_misc_candidates.elf", "elf_sha256": sha(elf)}
    report_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": "passed", "cases": len(details), "report": str(report_path)}, indent=2))


if __name__ == "__main__":
    run()
