"""Differentially verify PowerPC cache range and global cache routines."""
import hashlib
import json
import os
import subprocess

from dol import Dol
from ppc_harness import ROOT, PowerPCMachine, begin_report, load_default_tools
from elftools.elf.elffile import ELFFile
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_PC

FUNCTIONS = {
    "DCInvalidateRange": (0x80089CF4, 470),
    "DCFlushRange": (0x80089D20, 86),
    "func_80089D50": (0x80089D50, 54),
    "func_80089D80": (0x80089D80, 86),
    "func_80089DAC": (0x80089DAC, 54),
    "func_80089DD8": (0x80089DD8, 982),
    "func_80089E30": (0x80089E30, 470),
}
report_path = ROOT / "build/research/cache-range-verification.json"
begin_report(report_path)
zig, linker = load_default_tools()
env = os.environ.copy()
for key, name in (("ZIG_GLOBAL_CACHE_DIR", "experiment-cache-range-global"),
                  ("ZIG_LOCAL_CACHE_DIR", "experiment-cache-range-local")):
    cache = ROOT / "build" / name
    cache.mkdir(parents=True, exist_ok=True)
    env[key] = str(cache)
obj, elf = ROOT / "build/research/cache_range.o", ROOT / "build/research/cache_range.elf"
source = ROOT / "research/cache_range_candidates.cpp"
subprocess.run([str(zig), "c++", "-target", "powerpc-freestanding-none", "-O2",
                "-ffreestanding", "-fno-exceptions", "-fno-rtti", "-fno-stack-protector",
                "-ffp-contract=off", "-fno-vectorize", "-fno-slp-vectorize", "-fno-pic",
                "-fno-builtin", "-nostdlib", "-c", str(source), "-o", str(obj)],
               cwd=ROOT, env=env, check=True)
subprocess.run([str(linker), "-m", "elf32ppc", "-T", str(ROOT / "research/cache_range_test.ld"),
                *sum((['-u', name] for name in FUNCTIONS), []), str(obj), "-o", str(elf)],
               cwd=ROOT, check=True)
with elf.open("rb") as f:
    symbols = ELFFile(f).get_section_by_name(".symtab")
    candidate_addresses = {name: symbols.get_symbol_by_name(name)[0]["st_value"]
                           for name in (*FUNCTIONS, "cache_range_seed_hid2")}
dol = Dol(ROOT / "baserom.dol")
fixtures = [(base + offset, length) for base in (0x80010000, 0x80100000)
            for offset in (0, 1, 15, 31)
            for length in (0, 1, 16, 31, 32, 33, 49, 64, 65, 97)]
for name, (address, expected_xo) in FUNCTIONS.items():
    for case, (start, length) in enumerate(fixtures):
        observations = []
        for candidate in (False, True):
            machine_functions = {name: (address, None),
                "cache_range_seed_hid2": (candidate_addresses["cache_range_seed_hid2"], None),
                }
            machine = PowerPCMachine(dol, machine_functions, elf=elf,
                                     use_original_symbols=not candidate)
            if name == "func_80089E30":
                machine.cpu.mem_map(0xE0000000, 0x10000)
            hid2_input = ((0x10000000, 0x10000001, 0xF0000000, 0xFFFFFFFF)[case % 4]
                          if name == "func_80089E30" else 0)
            cache_ops = []
            syscalls = []
            hid2_state = [hid2_input]

            def instruction_hook(uc, pc, size, _):
                word = int.from_bytes(uc.mem_read(pc, 4), "big")
                if word >> 26 == 31:
                    xo = (word >> 1) & 0x3FF
                    spr = (((word >> 11) & 31) << 5) | ((word >> 16) & 31)
                    if spr == 920 and xo in (339, 467):
                        register = (word >> 21) & 31
                        if xo == 339:
                            uc.reg_write(UC_PPC_REG_0 + register, hid2_state[0])
                        else:
                            hid2_state[0] = uc.reg_read(UC_PPC_REG_0 + register)
                        uc.reg_write(UC_PPC_REG_PC, pc + 4)
                    elif xo in (470, 86, 54, 982):
                        cache_ops.append(xo)
                elif word == 0x44000002:
                    # The test harness has no GameCube OS syscall dispatcher.
                    # Model this cache-sync syscall as a returning service call.
                    syscalls.append(pc)
                    uc.reg_write(UC_PPC_REG_PC, pc + 4)

            hook = machine.cpu.hook_add(UC_HOOK_CODE, instruction_hook)
            if name == "func_80089E30":
                machine.call("cache_range_seed_hid2", hid2_input)
            machine.call(name, start, length)
            expected_count = (512 if name == "func_80089E30" else
                              (0 if length == 0 else (length + (start & 31) + 31) >> 5))
            if len(cache_ops) != expected_count or any(op != expected_xo for op in cache_ops):
                raise SystemExit(json.dumps({"status": "failed", "function": name,
                    "case": case, "address": hex(start), "length": length,
                    "expected_ops": expected_count, "candidate": candidate, "observed": cache_ops}))
            expected_syscalls = int(length != 0 and name in ("DCFlushRange", "func_80089D50"))
            if len(syscalls) != expected_syscalls:
                raise SystemExit(json.dumps({"status": "failed", "function": name,
                    "case": case, "length": length, "expected_syscalls": expected_syscalls,
                    "observed_syscalls": syscalls}))
            hid2_result = None
            if name == "func_80089E30":
                hid2_result = hid2_state[0]
                if hid2_result != (hid2_input & ~0x10000000):
                    raise SystemExit(json.dumps({"status": "failed", "function": name,
                        "case": case, "input_hid2": hid2_input, "output_hid2": hid2_result}))
            machine.cpu.hook_del(hook)
            observations.append((tuple(cache_ops), len(syscalls), hid2_result,
                                 machine.cpu.reg_read(UC_PPC_REG_1)))
        if observations[0] != observations[1]:
            raise SystemExit(json.dumps({"status": "failed", "function": name,
                "case": case, "original": observations[0], "candidate": observations[1]}))
tracked = [ROOT / "research/cache_range_candidates.cpp",
           ROOT / "research/cache_range_test.ld", ROOT / "tools/experiment_cache_range.py"]
report = {"status": "passed", "suite": "cache_range_helpers", "cases": len(fixtures),
          "calls_compared": {name: len(fixtures) for name in FUNCTIONS},
          "per_function_addresses": {name: address for name, (address, _) in FUNCTIONS.items()},
          "comparison": "original and C cache-operation type/count and restored stack across 80 range cases per function; HID2 clear-bit behavior across four initial values for func_80089E30; code hook models sc as a returning cache-sync service call",
          "source_sha256": {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest()
                            for p in tracked},
          "elf_path": "build/research/cache_range.elf",
          "elf_sha256": hashlib.sha256(elf.read_bytes()).hexdigest()}
report_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
print(json.dumps({"status": "passed", "functions": len(FUNCTIONS),
                  "cases_per_function": len(fixtures),
                  "report": "build/research/cache-range-verification.json"}))



