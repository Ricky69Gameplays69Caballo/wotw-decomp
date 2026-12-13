"""Differentially verify the frontend descriptor cleanup/forwarding wrapper."""
import hashlib
import json
import struct
from pathlib import Path

from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_4, UC_PPC_REG_PC, UC_PPC_REG_LR

from dol import Dol
from ppc_harness import ROOT, PowerPCMachine, compile_cpp, load_default_tools

NAME, ADDRESS, STATE = "func_800C77BC", 0x800C77BC, 0x80189E00
FIRST_SERVICE, SECOND_SERVICE = 0x80090C1C, 0x80090C8C
FIRST_SITE, SECOND_SITE = 0x800C77F0, 0x800C77FC

def main():
    out = ROOT / "build/research"
    out.mkdir(parents=True, exist_ok=True)
    report_path = out / "func-800C77BC-verification.json"
    report_path.write_text(json.dumps({"status": "not_verified"}, indent=2) + "\n")
    dol = Dol(ROOT / "baserom.dol")
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "frontend_misc_candidates")
    functions = {NAME: (ADDRESS, "gpr")}
    machines = [PowerPCMachine(dol, functions), PowerPCMachine(dol, functions, elf=elf)]
    traces = [[] for _ in machines]
    for idx, (machine, trace) in enumerate(zip(machines, traces)):
        if idx == 0:
            sites = (FIRST_SITE, SECOND_SITE)
            def intercept(cpu, address, size, data, sink=trace):
                sink.append((address, cpu.reg_read(UC_PPC_REG_3), cpu.reg_read(UC_PPC_REG_4)))
                cpu.reg_write(UC_PPC_REG_PC, address + 4)
            for site in sites:
                machine.cpu.hook_add(UC_HOOK_CODE, intercept, begin=site, end=site)
        else:
            services = (FIRST_SERVICE, SECOND_SERVICE)
            def intercept(cpu, address, size, data, sink=trace):
                sink.append((address, cpu.reg_read(UC_PPC_REG_3), cpu.reg_read(UC_PPC_REG_4)))
                cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))
            for service in services:
                machine.cpu.hook_add(UC_HOOK_CODE, intercept, begin=service, end=service)

    cases = [(state, a, b) for state in (0, 1, 0xFFFFFFFF, 0x80123456)
             for a, b in ((0, 0), (1, 2), (0xFFFFFFFF, 0x80000000))]
    for state, first, second in cases:
        ends = []
        for machine, trace in zip(machines, traces):
            machine.cpu.mem_write(STATE, struct.pack(">I", state))
            trace.clear()
            result = machine.call(NAME, first, second)
            ends.append((result, machine.cpu.reg_read(UC_PPC_REG_1),
                         struct.unpack(">I", machine.cpu.mem_read(STATE, 4))[0]))
        expected_original = ([(FIRST_SITE, 0)] if state != 0 else []) + [(SECOND_SITE, first, second)]
        normalized_original = [(address, a) if address == FIRST_SITE else (address, a, b)
                               for address, a, b in traces[0]]
        if normalized_original != expected_original:
            raise SystemExit(f"FAIL original service trace {(state, first, second)}: {traces[0]}")
        expected_candidate = ([(FIRST_SERVICE, 0)] if state != 0 else []) + [(SECOND_SERVICE, first, second)]
        normalized_candidate = [(address, a) if address == FIRST_SERVICE else (address, a, b)
                                for address, a, b in traces[1]]
        if normalized_candidate != expected_candidate or ends[0] != ends[1] or ends[0][0] != second or ends[0][2] != 0:
            raise SystemExit(f"FAIL candidate/differential {(state, first, second)}: {traces}, {ends}")

    source = ROOT / "research/frontend_misc_candidates.cpp"
    report = {"status": "passed", "dol_sha1": dol.sha1, "name": NAME,
              "address": f"0x{ADDRESS:08X}", "size": 92,
              "calls_compared": {NAME: len(cases)}, "per_function_addresses": {NAME: ADDRESS},
              "dependencies": ["func_80090C1C", "func_80090C8C"],
              "source_sha256": {"research/frontend_misc_candidates.cpp": hashlib.sha256(source.read_bytes()).hexdigest()},
              "elf_path": "build/research/frontend_misc_candidates.elf",
              "elf_sha256": hashlib.sha256(elf.read_bytes()).hexdigest(), "commands": commands}
    report_path.write_text(json.dumps(report, indent=2) + "\n")
    print(f"PASS: {NAME} differential cases={len(cases)}")

if __name__ == "__main__":
    main()
