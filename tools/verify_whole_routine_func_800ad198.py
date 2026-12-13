"""Differentially verify the whole original routine func_800AD198 (guarded free-list pop) against the pristine DOL.

func_80088140 (0x80088140, bl site 0x800AD1AC) is intercepted and returns a scripted record P whose word P[1] points at A with A[1] random;
func_800AD0EC (0x800AD0EC, site 0x800AD20C) is intercepted: the frame linked into A[1] is read (its words and the anchor-address offset relative to
the frame are recorded) and a random result returned in r3 (the routine passes it through). The free-list table at 0x80188344 is random
(about a third of the entries zero, the others pointing at cells whose first word is random). Return value, calls, table, cells and A are compared.
"""
import hashlib
import json
import random
import struct
import sys
from pathlib import Path

from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_LR, UC_PPC_REG_MSR, UC_PPC_REG_PC

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

NAME = "func_800AD198"
START = 0x800AD198
GET, CARVE = 0x80088140, 0x800AD0EC
SITES = {0x800AD1AC: GET, 0x800AD20C: CARVE}
TABLE = 0x80188344
P, A, CELLS = 0x80500000, 0x80500100, 0x80600000
REPORT = ROOT / "build/research/whole-routine-func-800ad198-verification.json"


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
    state = {"events": [], "value": 0}

    def u32(cpu, address):
        return struct.unpack(">I", bytes(cpu.mem_read(address, 4)))[0]

    def hook(cpu, address, size, data):
        if address == GET:
            state["events"].append("get")
            cpu.reg_write(UC_PPC_REG_3, P)
            cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))
        elif address == CARVE:
            frame = u32(cpu, A + 4)
            state["events"].append(("carve", cpu.reg_read(UC_PPC_REG_3), u32(cpu, frame), u32(cpu, frame + 4),
                (u32(cpu, frame + 8) - frame) & 0xFFFFFFFF))
            cpu.reg_write(UC_PPC_REG_3, state["value"])
            cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))

    for machine in (original, candidate):
        machine.cpu.hook_add(UC_HOOK_CODE, hook)

    rng = random.Random(0xAD198)
    cases = [rng.getrandbits(32) for _ in range(256)]

    def run(machine, start, seed):
        local = random.Random(seed)
        cpu = machine.cpu
        for i in range(32):
            cpu.reg_write(UC_PPC_REG_0 + i, 0)
        cpu.mem_write(CELLS, bytes(local.getrandbits(8) for _ in range(0x400)))
        cpu.mem_write(P, struct.pack(">II", local.getrandbits(32), A))
        cpu.mem_write(A, struct.pack(">II", local.getrandbits(32), local.getrandbits(32)))
        entries = []
        for _ in range(0x40):
            entries.append(0 if local.random() < 0.34 else CELLS + local.randrange(0, 0x100) * 4)
        cpu.mem_write(TABLE, b"".join(struct.pack(">I", e) for e in entries))
        state["events"] = []
        state["value"] = local.getrandbits(32)
        cpu.reg_write(UC_PPC_REG_3, local.randrange(1, 129))
        cpu.reg_write(UC_PPC_REG_1, STACK)
        cpu.reg_write(UC_PPC_REG_LR, STOP)
        cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
        cpu.ctl_flush_tb()
        cpu.emu_start(start, STOP, count=100000)
        if cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError({"reason": "did not return"})
        return (cpu.reg_read(UC_PPC_REG_3), list(state["events"]), bytes(cpu.mem_read(TABLE, 0x100)),
                bytes(cpu.mem_read(CELLS, 0x400)), bytes(cpu.mem_read(P, 8)), bytes(cpu.mem_read(A, 8)))

    for index_case, seed in enumerate(cases):
        expected = run(original, START, seed)
        actual = run(candidate, candidate.symbols[NAME], seed)
        if actual != expected:
            raise AssertionError({"case": index_case, "seed": seed, "expected": expected[:2] + expected[4:], "actual": actual[:2] + actual[4:]})

    source = ROOT / "research/whole_routine_candidates.cpp"
    linker_script = ROOT / "research/whole_routine_candidates.ld"
    report = {"status": "passed", "calls_compared": {NAME: len(cases)}, "dol_sha1": dol.sha1,
        "address": hex(START), "routes": ["return via LR"],
        "scope": "Whole-routine differential check of func_800AD198: 256 cases with sizes 1..128 and a random free-list table. func_80088140 (scripted record) and func_800AD0EC (random r3 returned; the stack frame linked into A[1] is read: its saved word, handler word and anchor offset are compared) are intercepted at decoded bl sites. Return value, calls, table, cells and the P/A words are compared. The anchor slot below the frame is uninitialized in the original and only its address is compared.",
        "dependencies": [{"name": "func_80088140", "address": hex(GET), "treatment": "verified; intercepted at decoded bl site 0x800AD1AC"},
            {"name": "func_800AD0EC", "address": hex(CARVE), "treatment": "verified; intercepted at decoded bl site 0x800AD20C"}],
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
            "research/whole_routine_candidates.cpp": sha(source),
            "research/whole_routine_candidates.ld": sha(linker_script),
            "tools/verify_whole_routine_func_800ad198.py": sha(Path(__file__))},
        "elf_path": "build/research/whole_routine_candidates.elf",
        "elf_sha256": sha(elf), "compile_commands": commands}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"PASS: {len(cases)} pristine-DOL func_800AD198 whole-routine comparisons")


if __name__ == "__main__":
    main()
