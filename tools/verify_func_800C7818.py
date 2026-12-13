"""Differentially verify the frontend descriptor mode router."""
import hashlib
import json
import struct
from pathlib import Path

from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_4, UC_PPC_REG_5, UC_PPC_REG_PC, UC_PPC_REG_LR

from dol import Dol
from ppc_harness import ROOT, PowerPCMachine, compile_cpp, load_default_tools

NAME, ADDRESS, STATE = "func_800C7818", 0x800C7818, 0x80189E00
MODE_SERVICE, MODE_SITE = 0x8007F4A8, 0x800C7844
FIRST_SERVICE, SECOND_SERVICE = 0x80090C1C, 0x80090C8C
FIRST_SITE, SECOND_SITE = 0x800C77F0, 0x800C77FC

def main():
    out = ROOT / "build/research"
    out.mkdir(parents=True, exist_ok=True)
    report_path = out / "func-800C7818-verification.json"
    report_path.write_text(json.dumps({"status": "not_verified"}, indent=2) + "\n")
    dol = Dol(ROOT / "baserom.dol")
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "frontend_misc_candidates")
    functions = {NAME: (ADDRESS, "gpr")}
    machines = [PowerPCMachine(dol, functions), PowerPCMachine(dol, functions, elf=elf)]
    traces = [[] for _ in machines]
    for index, (machine, trace) in enumerate(zip(machines, traces)):
        if index == 0:
            def intercept(cpu, address, size, data, sink=trace):
                a, b = cpu.reg_read(UC_PPC_REG_3), cpu.reg_read(UC_PPC_REG_4)
                sink.append((address, a, b))
                if address == MODE_SITE:
                    cpu.reg_write(UC_PPC_REG_3, (a + 0x1234) & 0xFFFFFFFF)
                cpu.reg_write(UC_PPC_REG_PC, address + 4)
            for site in (MODE_SITE, FIRST_SITE, SECOND_SITE):
                machine.cpu.hook_add(UC_HOOK_CODE, intercept, begin=site, end=site)
        else:
            def intercept_mode(cpu, address, size, data, sink=trace):
                a = cpu.reg_read(UC_PPC_REG_3)
                sink.append((address, a, 0))
                cpu.reg_write(UC_PPC_REG_3, (a + 0x1234) & 0xFFFFFFFF)
                cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))
            machine.cpu.hook_add(UC_HOOK_CODE, intercept_mode, begin=MODE_SERVICE, end=MODE_SERVICE)
            def intercept_file(cpu, address, size, data, sink=trace):
                sink.append((address, cpu.reg_read(UC_PPC_REG_3), cpu.reg_read(UC_PPC_REG_4)))
                cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))
            for service in (FIRST_SERVICE, SECOND_SERVICE):
                machine.cpu.hook_add(UC_HOOK_CODE, intercept_file, begin=service, end=service)

    cases = [(mode, state, first, second)
             for mode in (0, 1, 2, 3, 0xFFFFFFFF, 0x7FFFFFFF)
             for state in (0, 1)
             for first, second in ((0, 0), (0x12345678, 0x87654321))]
    for mode, state, first, second in cases:
        ends = []
        for machine, trace in zip(machines, traces):
            machine.cpu.mem_write(STATE, struct.pack(">I", state))
            trace.clear()
            result = machine.call(NAME, mode, first, second)
            ends.append((result, machine.cpu.reg_read(UC_PPC_REG_1),
                         struct.unpack(">I", machine.cpu.mem_read(STATE, 4))[0]))
        if mode in (1, 2):
            expected_original = ([(FIRST_SITE, 0)] if state else []) + [(SECOND_SITE, first, second)]
            expected_candidate = ([(FIRST_SERVICE, 0)] if state else []) + [(SECOND_SERVICE, first, second)]
            got_original = [(a, b) if a == FIRST_SITE else (a, b, c) for a, b, c in traces[0]]
            got_candidate = [(a, b) if a == FIRST_SERVICE else (a, b, c) for a, b, c in traces[1]]
            expected_return = second
        elif mode == 0:
            expected_original = expected_candidate = []
            got_original, got_candidate = traces
            expected_return = 0xFFFFFFFF
        else:
            expected_original = [(MODE_SITE, mode, first)]
            expected_candidate = [(MODE_SERVICE, mode, 0)]
            got_original, got_candidate = traces
            expected_return = (mode + 0x1234) & 0xFFFFFFFF
        expected_state = 0 if mode in (1, 2) else state
        if (got_original != expected_original or got_candidate != expected_candidate or
                ends[0] != ends[1] or ends[0][0] != expected_return or ends[0][2] != expected_state):
            raise SystemExit(f"FAIL {(mode, state, first, second)}: {traces}; {ends}")

    source = ROOT / "research/frontend_misc_candidates.cpp"
    report = {"status": "passed", "dol_sha1": dol.sha1, "name": NAME,
              "address": f"0x{ADDRESS:08X}", "size": 80,
              "calls_compared": {NAME: len(cases)}, "per_function_addresses": {NAME: ADDRESS},
              "dependencies": ["func_800C77BC", "func_8007F4A8"],
              "source_sha256": {"research/frontend_misc_candidates.cpp": hashlib.sha256(source.read_bytes()).hexdigest()},
              "elf_path": "build/research/frontend_misc_candidates.elf",
              "elf_sha256": hashlib.sha256(elf.read_bytes()).hexdigest(), "commands": commands}
    report_path.write_text(json.dumps(report, indent=2) + "\n")
    print(f"PASS: {NAME} differential cases={len(cases)}")

if __name__ == "__main__":
    main()
