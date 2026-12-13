"""Differentially test the unsigned floating-point conversion helper."""
import hashlib
import json
import os
import struct
import subprocess

from dol import Dol
from ppc_harness import ROOT, PowerPCMachine, begin_report, load_default_tools
from elftools.elf.elffile import ELFFile
from unicorn.ppc_const import UC_PPC_REG_1, UC_PPC_REG_FPR1

NAME, ADDRESS = "__cvt_fp2unsigned", 0x8007FF04
REPORT = ROOT / "build/research/cvt-fp2unsigned-verification.json"
begin_report(REPORT)
zig, linker = load_default_tools()
env = os.environ.copy()
for key, name in (("ZIG_GLOBAL_CACHE_DIR", "experiment-cvt-u32-global"),
                  ("ZIG_LOCAL_CACHE_DIR", "experiment-cvt-u32-local")):
    cache = ROOT / "build" / name
    cache.mkdir(parents=True, exist_ok=True)
    env[key] = str(cache)
obj = ROOT / "build/research/cvt_fp2unsigned.o"
elf = ROOT / "build/research/cvt_fp2unsigned.elf"
source = ROOT / "research/cvt_fp2unsigned_candidates.cpp"
subprocess.run([str(zig), "c++", "-target", "powerpc-freestanding-none", "-O2",
                "-ffreestanding", "-fno-exceptions", "-fno-rtti", "-fno-stack-protector",
                "-ffp-contract=off", "-fno-vectorize", "-fno-slp-vectorize", "-fno-pic",
                "-fno-builtin", "-nostdlib", "-c", str(source), "-o", str(obj)],
               cwd=ROOT, env=env, check=True)
subprocess.run([str(linker), "-m", "elf32ppc", "-T",
                str(ROOT / "research/cvt_fp2unsigned_test.ld"), "-u", NAME,
                str(obj), "-o", str(elf)], cwd=ROOT, check=True)
with elf.open("rb") as stream:
    symbols = ELFFile(stream).get_section_by_name(".symtab")
    candidate_address = symbols.get_symbol_by_name(NAME)[0]["st_value"]
dol = Dol(ROOT / "baserom.dol")
fixtures = [0.0, 0.75, 1.99, 127.9, 65535.99, 0x7FFFFFFF,
            0x7FFFFFFF + 0.9, 0x80000000, 0x80000000 + 0.99,
            0x80000001, 0xBFFFFFFF, 0xFFFFFFFE, 0xFFFFFFFF]
for case, value in enumerate(fixtures):
    outcomes = []
    bits = struct.unpack(">Q", struct.pack(">d", float(value)))[0]
    for candidate in (False, True):
        machine = PowerPCMachine(dol, {NAME: (ADDRESS, "gpr")}, elf=elf,
                                 use_original_symbols=not candidate)
        machine.cpu.reg_write(UC_PPC_REG_FPR1, bits)
        machine.call(NAME)
        outcomes.append((machine.cpu.reg_read(4), machine.cpu.reg_read(UC_PPC_REG_1)))
    if outcomes[0] != outcomes[1]:
        raise SystemExit(json.dumps({"status": "failed", "case": case,
            "input": value, "original": outcomes[0], "candidate": outcomes[1]}))
tracked = [ROOT / "research/cvt_fp2unsigned_candidates.cpp",
           ROOT / "research/cvt_fp2unsigned_test.ld", ROOT / "tools/experiment_cvt_fp2unsigned.py"]
report = {"status": "passed", "suite": "cvt_fp2unsigned", "cases": len(fixtures),
          "calls_compared": {NAME: len(fixtures)},
          "per_function_addresses": {NAME: ADDRESS},
          "comparison": "returned unsigned integer and restored stack for fractional values, the 2^31 branch boundary, and values through UINT32_MAX",
          "source_sha256": {str(path.relative_to(ROOT)): hashlib.sha256(path.read_bytes()).hexdigest()
                            for path in tracked},
          "elf_path": "build/research/cvt_fp2unsigned.elf",
          "elf_sha256": hashlib.sha256(elf.read_bytes()).hexdigest()}
REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
print(json.dumps({"status": "passed", "cases": len(fixtures),
                  "report": "build/research/cvt-fp2unsigned-verification.json"}))
