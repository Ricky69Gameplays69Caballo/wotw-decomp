"""Compare func_8007DF10's global synchronization/callback tail."""
import hashlib
import json
import struct
import sys
from pathlib import Path

from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3,
                               UC_PPC_REG_31, UC_PPC_REG_LR, UC_PPC_REG_PC,
                               UC_PPC_REG_CR, UC_PPC_REG_CTR, UC_PPC_REG_XER)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

ENTRY, SYMBOL = 0x8007E08C, "AudioReaderFloatSyncTailPath"
GLOBALS, OBJECT = 0x800000D4, 0x801E6000
FUNCTIONS = {SYMBOL: (ENTRY, None)}
CALLS = (0x8007EC8C, 0x8007EB64)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def run():
    report_path = ROOT / "build/research/audio-float-sync-tail-path-verification.json"
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(json.dumps({"status": "not_verified"}, indent=2) + "\n")
    dol = Dol(ROOT / "baserom.dol")
    zig, linker = load_default_tools()
    elf, _ = compile_cpp(zig, linker, "audio_stream_helpers_candidates",
                         extra_sources=(ROOT / "research/audio_copy_adapter_candidates.cpp",))
    original = PowerPCMachine(dol, FUNCTIONS)
    candidate = PowerPCMachine(dol, FUNCTIONS, elf=elf)
    call_traces = {m: [] for m in (original, candidate)}
    for machine in (original, candidate):
        def skip_helpers(cpu, address, size, data, target=machine):
            if address in CALLS:
                call_traces[target].append((address, cpu.reg_read(UC_PPC_REG_3)))
                cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))
        machine.cpu.hook_add(UC_HOOK_CODE, skip_helpers,
                             begin=CALLS[0], end=CALLS[1] + 4)

    scenarios = ((0x11110000, 0x11110000, 0),
                 (0x11110000, 0, 0),
                 (0x11110000, OBJECT, 0),
                 (0x11110000, OBJECT, 0xA500))
    details = []
    for index, (old_ptr, new_ptr, halfword) in enumerate(scenarios):
        for machine in (original, candidate):
            cpu = machine.cpu
            cpu.mem_write(OBJECT, bytes(0x300))
            cpu.mem_write(OBJECT + 0x1A2, struct.pack(">H", halfword))
            cpu.mem_write(GLOBALS, struct.pack(">II", old_ptr, new_ptr))
            for reg in range(32):
                cpu.reg_write(UC_PPC_REG_0 + reg, (0x1020304 * (reg + 1) + index) & 0xFFFFFFFF)
            cpu.reg_write(UC_PPC_REG_1, STACK)
            cpu.reg_write(UC_PPC_REG_31, 0x801E4B20)
            cpu.reg_write(UC_PPC_REG_LR, STOP)
            call_traces[machine].clear()
        original.cpu.emu_start(ENTRY, STOP, count=10000)
        candidate.cpu.emu_start(candidate.symbols[SYMBOL], STOP, count=10000)
        for register in (UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_31,
                         UC_PPC_REG_LR, UC_PPC_REG_CR, UC_PPC_REG_CTR, UC_PPC_REG_XER):
            a, b = original.cpu.reg_read(register), candidate.cpu.reg_read(register)
            if a != b:
                raise AssertionError({"case": index, "register": register, "original": hex(a), "candidate": hex(b)})
        for address, size in ((GLOBALS, 8), (OBJECT, 0x300)):
            if original.cpu.mem_read(address, size) != candidate.cpu.mem_read(address, size):
                raise AssertionError({"case": index, "memory": hex(address)})
        if call_traces[original] != call_traces[candidate]:
            raise AssertionError({"case": index, "calls": [call_traces[original], call_traces[candidate]]})
        details.append({"case": index, "globals": [hex(old_ptr), hex(new_ptr)],
                        "initial_halfword": hex(halfword), "calls": [[hex(a), hex(b)] for a, b in call_traces[original]]})

    inputs = ["research/audio_stream_helpers_candidates.cpp", "research/audio_copy_adapter_candidates.cpp",
              "research/audio_stream_helpers_candidates.ld", "tools/verify_audio_float_sync_tail_path.py",
              "tools/ppc_harness.py", "tools/dol.py", "tools/local/research-config.json", "baserom.dol"]
    report = {"status": "passed", "dol_sha1": dol.sha1, "candidate_symbol": SYMBOL,
              "candidate_address": candidate.symbols[SYMBOL], "original_entry": ENTRY,
              "cases": len(details), "cases_detail": details, "path_only": True,
              "function_inventory_credit": False, "byte_coverage_credit": 0,
              "scope": "Compares global pointer equality paths, callback calls and arguments, LR/r3 and preserved state, and the temporary halfword bit transition at object+0x1A2. Calls to func_8007EC8C and func_8007EB64 are intercepted as external helper boundaries; their internal effects are excluded.",
              "source_sha256": {p: sha(ROOT / p) for p in inputs},
              "elf_path": "build/research/audio_stream_helpers_candidates.elf", "elf_sha256": sha(elf)}
    report_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": "passed", "cases": len(details), "report": str(report_path)}, indent=2))


if __name__ == "__main__":
    run()
