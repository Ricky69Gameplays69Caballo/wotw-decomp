"""Differentially verify the invalid-file-handle diagnostic helper."""
import hashlib
import json
from pathlib import Path

from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_4, UC_PPC_REG_PC, UC_PPC_REG_LR

from dol import Dol
from ppc_harness import ROOT, PowerPCMachine, compile_cpp, load_default_tools

NAME, ADDRESS, SERVICE, CALL_SITE, MESSAGE = "func_800C7750", 0x800C7750, 0x800E4F70, 0x800C777C, 0x80209320

def main():
    out = ROOT / "build/research"
    out.mkdir(parents=True, exist_ok=True)
    report_path = out / "func-800C7750-verification.json"
    report_path.write_text(json.dumps({"status": "not_verified"}, indent=2) + "\n")
    dol = Dol(ROOT / "baserom.dol")
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "frontend_misc_candidates")
    functions = {NAME: (ADDRESS, None)}
    machines = [PowerPCMachine(dol, functions), PowerPCMachine(dol, functions, elf=elf)]
    observations = [[] for _ in machines]
    for machine, seen in zip(machines, observations):
        def service(cpu, address, size, data, sink=seen):
            sink.append(cpu.reg_read(UC_PPC_REG_3))
            cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))
        machine.cpu.hook_add(UC_HOOK_CODE, service, begin=SERVICE, end=SERVICE)
        def original_call(cpu, address, size, data, sink=seen):
            sink.append(cpu.reg_read(UC_PPC_REG_3))
            cpu.reg_write(UC_PPC_REG_PC, CALL_SITE + 4)
        if machine is machines[0]:
            machine.cpu.hook_add(UC_HOOK_CODE, original_call, begin=CALL_SITE, end=CALL_SITE)

    cases = [(enabled, descriptor) for enabled in (0, 1, -1, 0x12345678)
             for descriptor in (0, 1, 0xFFFF, 0x10000, 0xFFFFFFFF, 0x7FFFFFFF)]
    for enabled, descriptor in cases:
        observations[0].clear(); observations[1].clear()
        end_state = []
        for machine in machines:
            machine.call(NAME, enabled, descriptor)
            end_state.append((machine.cpu.reg_read(UC_PPC_REG_1), machine.cpu.reg_read(UC_PPC_REG_3)))
        expected = [MESSAGE] if descriptor == 0xFFFF and enabled != 0 else []
        if observations[0] != expected or observations[1] != expected or end_state[0] != end_state[1]:
            raise SystemExit(f"FAIL: args {(enabled, descriptor)}: calls={observations}, state={end_state}")

    source = ROOT / "research/frontend_misc_candidates.cpp"
    report = {"status": "passed", "dol_sha1": dol.sha1, "name": NAME,
              "address": f"0x{ADDRESS:08X}", "size": 64, "calls_compared": {NAME: len(cases)},
              "per_function_addresses": {NAME: ADDRESS},
              "coverage": "descriptor sentinel and enabled predicate; diagnostic service arguments/order; stack and return registers",
              "service": f"0x{SERVICE:08X}", "message": f"0x{MESSAGE:08X}",
              "source_sha256": {"research/frontend_misc_candidates.cpp": hashlib.sha256(source.read_bytes()).hexdigest()},
              "elf_path": "build/research/frontend_misc_candidates.elf",
              "elf_sha256": hashlib.sha256(elf.read_bytes()).hexdigest(), "commands": commands}
    report_path.write_text(json.dumps(report, indent=2) + "\n")
    print(f"PASS: {NAME} differential cases={len(cases)}")

if __name__ == "__main__":
    main()
