"""Differentially verify the C reconstruction of the SI type wrapper."""
import hashlib
import json
import struct
import subprocess
from pathlib import Path

from dol import Dol
from ppc_harness import ROOT, PowerPCMachine, load_default_tools
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3,
                               UC_PPC_REG_LR)

FUNCTION = "func_800926E4"
ADDRESS = 0x800926E4
SI_GET_TYPE = 0x80092298
NORMALIZE_TYPE = 0x80092598
REPORT = ROOT / "build/research/controller-wrapper-verification.json"
CASES = ((0, 0x0000), (1, 0x1234), (3, 0x0040), (7, 0x7FFF))


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def compile_candidate():
    zig, linker = load_default_tools()
    out = ROOT / "build/research"
    out.mkdir(parents=True, exist_ok=True)
    source = ROOT / "research/si_wrapper_candidates.cpp"
    obj = out / "si_wrapper_candidates.o"
    elf = out / "si_wrapper_candidates.elf"
    subprocess.run([
        str(zig), "c++", "-target", "powerpc-freestanding-none", "-O2",
        "-ffreestanding", "-fno-exceptions", "-fno-rtti", "-fno-stack-protector",
        "-ffp-contract=off", "-fno-vectorize", "-fno-slp-vectorize", "-fno-pic",
        "-ffunction-sections", "-nostdlib", "-I", str(ROOT), "-I", str(ROOT / "include"),
        "-c", str(source), "-o", str(obj),
    ], cwd=ROOT, check=True)
    subprocess.run([
        str(linker), "-m", "elf32ppc", "-T", str(ROOT / "research/si_wrapper.ld"),
        "--gc-sections", "-u", FUNCTION,
        f"--defsym=SIGetType=0x{SI_GET_TYPE:X}",
        f"--defsym=func_80092598=0x{NORMALIZE_TYPE:X}",
        str(obj), "-o", str(elf),
    ], cwd=ROOT, check=True)
    return elf


def return_stub(value):
    return struct.pack(">II", 0x38600000 | (value & 0xFFFF), 0x4E800020)


def main():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(json.dumps({"status": "not_verified"}, indent=2) + "\n")
    dol_path = ROOT / "baserom.dol"
    dol = Dol(dol_path)
    elf = compile_candidate()
    functions = {FUNCTION: (ADDRESS, "gpr")}
    machines = [PowerPCMachine(dol, functions), PowerPCMachine(dol, functions, elf=elf)]
    event_buffers = [[], []]

    for index, machine in enumerate(machines):
        machine.cpu.mem_write(SI_GET_TYPE, return_stub(0))
        machine.cpu.mem_write(NORMALIZE_TYPE, bytes.fromhex("4e800020"))
        machine.cpu.ctl_flush_tb()

        def trace_helper(cpu, pc, size, user_data, output=event_buffers[index]):
            if pc == SI_GET_TYPE:
                output.append(("SIGetType", cpu.reg_read(UC_PPC_REG_3)))
            elif pc == NORMALIZE_TYPE:
                output.append(("func_80092598", cpu.reg_read(UC_PPC_REG_3)))

        machine.cpu.hook_add(UC_HOOK_CODE, trace_helper)

    results = []
    for channel, reported_type in CASES:
        case_results = []
        for machine_index, machine in enumerate(machines):
            machine.cpu.mem_write(SI_GET_TYPE, return_stub(reported_type))
            machine.cpu.ctl_flush_tb()
            event_buffers[machine_index].clear()
            result = machine.call(FUNCTION, channel)
            preserved = tuple(machine.cpu.reg_read(UC_PPC_REG_0 + reg)
                              for reg in range(14, 32))
            case_results.append({
                "result": result,
                "events": list(event_buffers[machine_index]),
                "stack_pointer": machine.cpu.reg_read(UC_PPC_REG_1),
                "link_register": machine.cpu.reg_read(UC_PPC_REG_LR),
                "callee_saved_gprs": preserved,
            })
        expected_events = [("SIGetType", channel), ("func_80092598", reported_type)]
        if case_results[0] != case_results[1]:
            raise AssertionError(f"DOL/candidate state differs for channel {channel}: {case_results}")
        if case_results[0]["events"] != expected_events:
            raise AssertionError(f"unexpected SI call flow for channel {channel}: {case_results[0]}")
        if case_results[0]["stack_pointer"] != 0x81FFF000:
            raise AssertionError(f"wrapper did not restore SP: {case_results[0]}")
        results.append({"channel": channel, "reported_type": reported_type,
                        "helper_trace": case_results[0]["events"],
                        "return": case_results[0]["result"]})

    sources = (
        "baserom.dol", "research/si_wrapper_candidates.cpp", "research/si_wrapper.ld",
        "tools/ppc_harness.py", "tools/dol.py", "tools/verify_controller_wrapper.py",
    )
    report = {
        "status": "passed",
        "dol_sha1": hashlib.sha1(dol_path.read_bytes()).hexdigest(),
        "source_sha256": {path: sha256(ROOT / path) for path in sources},
        "elf_path": "build/research/si_wrapper_candidates.elf",
        "elf_sha256": sha256(elf),
        "per_function": {FUNCTION: len(CASES)},
        "per_function_addresses": {FUNCTION: ADDRESS},
        "cases": results,
        "scope": "pristine DOL and compiled C wrapper each query SIGetType once with the input channel, forward the returned type once to func_80092598, preserve callee-saved GPRs, restore the stack and return the same result for four controlled type values",
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({"status": report["status"], "functions": len(report["per_function"]),
                      "cases": len(results), "report": str(REPORT)}, indent=2))


if __name__ == "__main__":
    main()
