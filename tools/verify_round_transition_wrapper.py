"""Verify the conditional round-transition wrapper with controlled callees."""
import hashlib
import json
import os
import struct
import subprocess

from dol import Dol
from ppc_harness import ROOT, PowerPCMachine, load_default_tools

NAME, ADDRESS = "func_80027F18", 0x80027F18
REFRESH, PRESENT = 0x800143B4, 0x80027F58
OBJECT, RECORDER = 0x81680000, 0x81800000
REPORT = ROOT / "build/research/round-transition-wrapper-verification.json"


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def build_candidate():
    zig, linker = load_default_tools()
    out = ROOT / "build/research"
    out.mkdir(parents=True, exist_ok=True)
    env = os.environ.copy()
    for key, name in (("ZIG_GLOBAL_CACHE_DIR", "round-transition-wrapper-zig-global"),
                      ("ZIG_LOCAL_CACHE_DIR", "round-transition-wrapper-zig-local")):
        cache = ROOT / "build" / name
        cache.mkdir(parents=True, exist_ok=True)
        env[key] = str(cache)
    source = ROOT / "research/round_transition_wrapper_candidates.cpp"
    obj, elf = out / "round_transition_wrapper.o", out / "round_transition_wrapper.elf"
    subprocess.run([
        str(zig), "c++", "-target", "powerpc-freestanding-none", "-O2",
        "-ffreestanding", "-fno-exceptions", "-fno-rtti", "-fno-stack-protector",
        "-fno-pic", "-ffunction-sections", "-nostdlib", "-c", str(source),
        "-o", str(obj),
    ], cwd=ROOT, env=env, check=True)
    subprocess.run([
        str(linker), "-m", "elf32ppc", "-T", str(ROOT / "research/round_transition_wrapper.ld"),
        "--gc-sections", "-u", NAME, str(obj), "-o", str(elf),
    ], cwd=ROOT, check=True)
    return elf


def install_dependency_stubs(machine):
    machine.cpu.mem_write(REFRESH, struct.pack(">I", 0x4E800020))
    # Record r3 at RECORDER and return. This isolates wrapper behavior from the
    # separate transition-presentation routine.
    words = (0x3CE08180, 0x60E70000, 0x90670000, 0x4E800020)
    machine.cpu.mem_write(PRESENT, struct.pack(">4I", *words))


def main():
    elf = build_candidate()
    dol = Dol(ROOT / "baserom.dol")
    functions = {NAME: (ADDRESS, None)}
    original = PowerPCMachine(dol, functions)
    candidate = PowerPCMachine(dol, functions, elf=elf, use_original_symbols=False)
    cases = []
    for active in (0, 1, 0xFFFFFFFF):
        for seed in range(4):
            for machine in (original, candidate):
                machine.cpu.mem_write(OBJECT, bytes(0x40))
                machine.cpu.mem_write(OBJECT + 0x20,
                                      ((active ^ (seed if active else 0)) & 0xFFFFFFFF).to_bytes(4, "big"))
                machine.cpu.mem_write(RECORDER, bytes(4))
                install_dependency_stubs(machine)
            values = []
            for machine in (original, candidate):
                machine.call(NAME, OBJECT)
                values.append(int.from_bytes(machine.cpu.mem_read(RECORDER, 4), "big"))
            expected = OBJECT if (active ^ (seed if active else 0)) & 0xFFFFFFFF else 0
            if values != [expected, expected]:
                raise AssertionError({"active": active, "seed": seed,
                                      "observed": values, "expected": expected})
            cases.append({"active_field": (active ^ (seed if active else 0)) & 0xFFFFFFFF,
                          "presentation_called": bool(expected)})

    files = ("baserom.dol", "research/round_transition_wrapper_candidates.cpp",
             "research/round_transition_wrapper.ld", "tools/verify_round_transition_wrapper.py",
             "tools/ppc_harness.py", "tools/dol.py")
    report = {
        "status": "passed", "dol_sha1": dol.sha1,
        "source_sha256": {path: sha256(ROOT / path) for path in files},
        "elf_path": "build/research/round_transition_wrapper.elf", "elf_sha256": sha256(elf),
        "per_function": {NAME: len(cases)}, "per_function_addresses": {NAME: ADDRESS},
        "cases": cases,
        "scope": "DOL and C wrapper matched 12 cases for the active-resource branch. Refresh and presentation callees use identical controlled stubs in both machines; tests establish wrapper routing only, not those callees' behavior.",
    }
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({"status": "passed", "function": NAME,
                      "comparisons": len(cases), "report": str(REPORT)}, indent=2))


if __name__ == "__main__":
    main()
