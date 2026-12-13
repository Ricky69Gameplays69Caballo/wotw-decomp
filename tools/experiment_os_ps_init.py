"""Differentially verify __OSPSInit against the original DOL."""
import hashlib
import json
import os
import subprocess

from dol import Dol
from ppc_harness import ROOT, PowerPCMachine, load_default_tools
from elftools.elf.elffile import ELFFile
from unicorn.ppc_const import UC_PPC_REG_1

NAME, ADDRESS = "__OSPSInit", 0x80088F2C
PROBE, SEED, TRACE = "ps_init_probe", "ps_init_seed", 0x81603000
zig, linker = load_default_tools()
env = os.environ.copy()
for key, name in (("ZIG_GLOBAL_CACHE_DIR", "experiment-os-ps-init-global"),
                  ("ZIG_LOCAL_CACHE_DIR", "experiment-os-ps-init-local")):
    cache = ROOT / "build" / name
    cache.mkdir(parents=True, exist_ok=True)
    env[key] = str(cache)
obj = ROOT / "build/research/os_ps_init.o"
elf = ROOT / "build/research/os_ps_init.elf"
source = ROOT / "research/os_ps_init_candidates.cpp"
subprocess.run([str(zig), "c++", "-target", "powerpc-freestanding-none", "-O2",
                "-ffreestanding", "-fno-exceptions", "-fno-rtti", "-fno-stack-protector",
                "-ffp-contract=off", "-fno-vectorize", "-fno-slp-vectorize", "-fno-pic",
                "-fno-builtin", "-nostdlib", "-c", str(source), "-o", str(obj)],
               cwd=ROOT, env=env, check=True)
subprocess.run([str(linker), "-m", "elf32ppc", "-T",
                str(ROOT / "research/os_ps_init_test.ld"), "-u", NAME, "-u", PROBE,
                str(obj), "-o", str(elf)], cwd=ROOT, check=True)
with elf.open("rb") as f:
    symtab = ELFFile(f).get_section_by_name(".symtab")
    probe_addr = symtab.get_symbol_by_name(PROBE)[0]["st_value"]
    seed_addr = symtab.get_symbol_by_name(SEED)[0]["st_value"]
dol = Dol(ROOT / "baserom.dol")
fixtures = [0, 0x1, 0x12345678, 0xFFFFFFFF]
for case, hid2 in enumerate(fixtures):
    results = []
    for candidate in (False, True):
        machine = PowerPCMachine(dol, {NAME: (ADDRESS, None), PROBE: (probe_addr, None),
                                      SEED: (seed_addr, None)},
                                 elf=elf, use_original_symbols=not candidate)
        # Seed HID2 with a value to exercise the OR operation; other SPRs start cleared.
        machine.cpu.mem_write(TRACE, b"\0" * 36)
        machine.call(SEED, hid2)
        machine.call(NAME)
        machine.call(PROBE, TRACE)
        sprs = tuple(int.from_bytes(machine.cpu.mem_read(TRACE + 4 * i, 4), "big") for i in range(9))
        results.append((sprs, machine.cpu.reg_read(UC_PPC_REG_1)))
    if results[0] != results[1]:
        raise SystemExit(json.dumps({"status": "failed", "case": case,
                                     "hid2": hid2, "original": results[0], "candidate": results[1]}))
tracked = [ROOT / "research/os_ps_init_candidates.cpp",
           ROOT / "research/os_ps_init_test.ld", ROOT / "tools/experiment_os_ps_init.py"]
report = {"status": "passed", "suite": "os_ps_init", "cases": len(fixtures),
          "calls_compared": {NAME: len(fixtures)}, "per_function_addresses": {NAME: ADDRESS},
          "comparison": "HID2, performance monitor SPRs 0x390-0x397, and restored stack after initialization",
          "source_sha256": {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest()
                            for p in tracked},
          "elf_path": "build/research/os_ps_init.elf",
          "elf_sha256": hashlib.sha256(elf.read_bytes()).hexdigest()}
(ROOT / "build/research/os-ps-init-verification.json").write_text(
    json.dumps(report, indent=2) + "\n", encoding="utf-8")
print(json.dumps({"status": "passed", "cases": len(fixtures),
                  "report": "build/research/os-ps-init-verification.json"}))
