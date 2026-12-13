"""Compare the saved-round-record copy routine against the pristine DOL."""
import hashlib
import json
import os
import subprocess

from dol import Dol
from ppc_harness import ROOT, PowerPCMachine, load_default_tools

NAME, ADDRESS = "func_80029E1C", 0x80029E1C
TEMPLATE, SNAPSHOT = 0x80173F60, 0x801A5B48
SIZE = 0xD0
REPORT = ROOT / "build/research/round-record-copy-verification.json"


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def build_candidate():
    zig, linker = load_default_tools()
    out = ROOT / "build/research"
    out.mkdir(parents=True, exist_ok=True)
    env = os.environ.copy()
    for key, name in (("ZIG_GLOBAL_CACHE_DIR", "round-record-zig-global"),
                      ("ZIG_LOCAL_CACHE_DIR", "round-record-zig-local")):
        cache = ROOT / "build" / name
        cache.mkdir(parents=True, exist_ok=True)
        env[key] = str(cache)
    source = ROOT / "research/round_record_copy_candidates.cpp"
    obj, elf = out / "round_record_copy.o", out / "round_record_copy.elf"
    subprocess.run([
        str(zig), "c++", "-target", "powerpc-freestanding-none", "-O2",
        "-ffreestanding", "-fno-exceptions", "-fno-rtti", "-fno-stack-protector",
        "-fno-pic", "-ffunction-sections", "-nostdlib", "-c", str(source),
        "-o", str(obj),
    ], cwd=ROOT, env=env, check=True)
    subprocess.run([
        str(linker), "-m", "elf32ppc", "-T", str(ROOT / "research/round_record_copy.ld"),
        "--gc-sections", "-u", NAME, str(obj), "-o", str(elf),
    ], cwd=ROOT, check=True)
    return elf


def prepare(machine, restore, slot, seed):
    src = bytes(((i * 37 + seed * 19) ^ (i >> 1)) & 0xFF for i in range(SIZE))
    dst = bytes((0xA5 ^ (i * 13 + seed)) & 0xFF for i in range(SIZE))
    machine.cpu.mem_write(TEMPLATE, src)
    machine.cpu.mem_write(SNAPSHOT, dst)
    return src, dst


def main():
    elf = build_candidate()
    dol = Dol(ROOT / "baserom.dol")
    functions = {NAME: (ADDRESS, None)}
    original = PowerPCMachine(dol, functions)
    candidate = PowerPCMachine(dol, functions, elf=elf, use_original_symbols=True)
    scenarios = [(restore, slot, seed)
                 for restore, slot in ((0, 0xFFFF), (1, 0xFFFF),
                                       (0xFFFFFFFF, 0xFFFF), (1, 0),
                                       (1, 0xFFFE))
                 for seed in range(4)]
    cases = []
    for restore, slot, seed in scenarios:
        prepared = [prepare(machine, restore, slot, seed) for machine in (original, candidate)]
        for machine in (original, candidate):
            machine.call(NAME, restore, slot)
        observed = [bytes(machine.cpu.mem_read(SNAPSHOT, SIZE)) for machine in (original, candidate)]
        if observed[0] != observed[1]:
            raise AssertionError({"restore": restore, "slot": slot, "seed": seed,
                                  "dol": observed[0].hex(), "candidate": observed[1].hex()})
        expected = prepared[0][0] if restore != 0 and slot == 0xFFFF else prepared[0][1]
        if observed[0] != expected:
            raise AssertionError({"restore": restore, "slot": slot, "seed": seed,
                                  "expected": expected.hex(), "observed": observed[0].hex()})
        cases.append({"restore": restore, "slot": slot, "seed": seed,
                      "copied": restore != 0 and slot == 0xFFFFFFFF})

    files = ("baserom.dol", "research/round_record_copy_candidates.cpp", "research/round_record_copy.ld",
             "tools/verify_round_record_copy.py", "tools/ppc_harness.py", "tools/dol.py")
    report = {
        "status": "passed", "dol_sha1": dol.sha1,
        "source_sha256": {path: sha256(ROOT / path) for path in files},
        "elf_path": "build/research/round_record_copy.elf", "elf_sha256": sha256(elf),
        "per_function": {NAME: len(cases)}, "per_function_addresses": {NAME: ADDRESS},
        "cases": cases,
        "scope": "Compared pristine DOL and C candidate over 20 parameter/data patterns. Verified both early-return guards and exact copy of all 0xD0 record bytes. No external calls are stubbed.",
    }
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({"status": "passed", "function": NAME,
                      "comparisons": len(cases), "bytes_copied": SIZE,
                      "report": str(REPORT)}, indent=2))


if __name__ == "__main__":
    main()
