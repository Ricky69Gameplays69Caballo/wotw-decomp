"""Differentially verify the terminal round-transition wrapper."""
import hashlib
import json
import os
import struct
import subprocess

from dol import Dol
from ppc_harness import ROOT, PowerPCMachine, load_default_tools

NAME, ADDRESS = "func_800292C8", 0x800292C8
REC = 0x81840000
REPORT = ROOT / "build/research/round-transition-finalize-verification.json"


def sha256(path): return hashlib.sha256(path.read_bytes()).hexdigest()


def build_candidate():
    zig, linker = load_default_tools()
    out = ROOT / "build/research"
    out.mkdir(parents=True, exist_ok=True)
    env = os.environ.copy()
    for key, name in (("ZIG_GLOBAL_CACHE_DIR", "round-finalize-zig-global"),
                      ("ZIG_LOCAL_CACHE_DIR", "round-finalize-zig-local")):
        cache = ROOT / "build" / name
        cache.mkdir(parents=True, exist_ok=True)
        env[key] = str(cache)
    source = ROOT / "research/round_transition_finalize_candidates.cpp"
    obj, elf = out / "round_transition_finalize.o", out / "round_transition_finalize.elf"
    subprocess.run([str(zig), "c++", "-target", "powerpc-freestanding-none", "-O2",
                    "-ffreestanding", "-fno-exceptions", "-fno-rtti",
                    "-fno-stack-protector", "-fno-pic", "-ffunction-sections",
                    "-nostdlib", "-c", str(source), "-o", str(obj)],
                   cwd=ROOT, env=env, check=True)
    subprocess.run([str(linker), "-m", "elf32ppc", "-T",
                    str(ROOT / "research/round_transition_finalize.ld"),
                    "--gc-sections", "-u", NAME, str(obj), "-o", str(elf)],
                   cwd=ROOT, check=True)
    return elf


def run(machine):
    machine.cpu.mem_write(REC, bytes(4))
    # Identical call recorder for the dependent routine in both executions.
    machine.cpu.mem_write(0x800143B4, struct.pack(">5I", 0x3CC08184, 0x80E60000,
        0x38E70001, 0x90E60000, 0x4E800020))
    machine.call(NAME)
    return int.from_bytes(machine.cpu.mem_read(REC, 4), "big")


def main():
    elf = build_candidate()
    dol = Dol(ROOT / "baserom.dol")
    functions = {NAME: (ADDRESS, "gpr")}
    observations = []
    for candidate in (False, True):
        machine = PowerPCMachine(dol, functions,
            **({"elf": elf, "use_original_symbols": False} if candidate else {}))
        observations.append(run(machine))
    if observations != [1, 1]:
        raise AssertionError({"dependent_calls": observations})
    paths = ("baserom.dol", "asm/text_0x8001009c.s",
             "research/round_transition_finalize_candidates.cpp",
             "research/round_transition_finalize.ld", "tools/verify_round_transition_finalize.py",
             "tools/ppc_harness.py", "tools/dol.py")
    report = {"status": "passed", "dol_sha1": dol.sha1,
              "source_sha256": {p: sha256(ROOT / p) for p in paths},
              "elf_path": "build/research/round_transition_finalize.elf",
              "elf_sha256": sha256(elf), "per_function": {NAME: 1},
              "per_function_addresses": {NAME: ADDRESS},
              "cases": [{"scenario": "single terminal-path invocation",
                         "dependent_call_count": observations[0]}],
              "scope": "Original 28-byte DOL wrapper and C candidate each invoke the same stubbed func_800143B4 exactly once and return normally. This verifies the wrapper's dependency dispatch, not the callee's behavior."}
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({"status": "passed", "function": NAME,
                      "dependent_calls": observations[0], "report": str(REPORT)}, indent=2))


if __name__ == "__main__": main()
