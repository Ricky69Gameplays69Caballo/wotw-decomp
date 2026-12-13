"""Differentially verify the C frontend initialization wrapper."""
import hashlib
import json
import struct
import subprocess
from pathlib import Path

from dol import Dol
from ppc_harness import ROOT, PowerPCMachine, load_default_tools
from elftools.elf.elffile import ELFFile
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_4,
                               UC_PPC_REG_LR)

FUNCTION = "func_800CA01C"
ADDRESS = 0x800CA01C
HELPER = 0x800CA040
NEW_FUNCTION = "func_800C7ED0"
NEW_ADDRESS = 0x800C7ED0
NEW_HELPER = 0x800C82DC
NEW_CALLBACK = 0x800C7CD0
ASSET_WRAPPER = "func_800AD234"
ASSET_WRAPPER_ADDRESS = 0x800AD234
ASSET_HELPER = 0x800ACD24
REPORT = ROOT / "build/research/frontend-init-wrapper-verification.json"
RESULTS = (0, 1, 0x1234, 0x7FFF)


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def compile_candidate():
    zig, linker = load_default_tools()
    out = ROOT / "build/research"
    out.mkdir(parents=True, exist_ok=True)
    source = ROOT / "research/frontend_init_wrapper_candidates.cpp"
    obj = out / "frontend_init_wrapper_candidates.o"
    elf = out / "frontend_init_wrapper_candidates.elf"
    subprocess.run([
        str(zig), "c++", "-target", "powerpc-freestanding-none", "-O2",
        "-ffreestanding", "-fno-exceptions", "-fno-rtti", "-fno-stack-protector",
        "-ffp-contract=off", "-fno-vectorize", "-fno-slp-vectorize", "-fno-pic",
        "-ffunction-sections", "-nostdlib", "-I", str(ROOT), "-I", str(ROOT / "include"),
        "-c", str(source), "-o", str(obj),
    ], cwd=ROOT, check=True)
    subprocess.run([
        str(linker), "-m", "elf32ppc", "-T", str(ROOT / "research/frontend_init_wrapper.ld"),
        "--gc-sections", "-u", FUNCTION, "-u", NEW_FUNCTION, "-u", ASSET_WRAPPER,
        f"--defsym={ASSET_WRAPPER}=0x{ASSET_WRAPPER_ADDRESS:X}",
        f"--defsym=func_800ACD24=0x{ASSET_HELPER:X}",
        f"--defsym=func_800CA040=0x{HELPER:X}",
        f"--defsym=func_800C82DC=0x{NEW_HELPER:X}",
        f"--defsym=func_800C7CD0=0x{NEW_CALLBACK:X}",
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
    with elf.open("rb") as stream:
        image = ELFFile(stream)
        symbols = image.get_section_by_name(".symtab")
        candidate_symbol = next(s for s in symbols.iter_symbols() if s.name == NEW_FUNCTION)
        candidate_body = None
        for segment in image.iter_segments():
            if segment["p_type"] == "PT_LOAD" and segment["p_vaddr"] <= NEW_ADDRESS < segment["p_vaddr"] + segment["p_filesz"]:
                offset = NEW_ADDRESS - segment["p_vaddr"]
                candidate_body = segment.data()[offset:offset + candidate_symbol["st_size"]]
                break
    original_body = dol.read(NEW_ADDRESS, 40)
    if candidate_symbol["st_value"] != NEW_ADDRESS or candidate_symbol["st_size"] != 40 or candidate_body != original_body:
        raise AssertionError({"address": candidate_symbol["st_value"], "size": candidate_symbol["st_size"],
                              "candidate": candidate_body.hex() if candidate_body else None,
                              "original": original_body.hex()})
    functions = {FUNCTION: (ADDRESS, "gpr"), NEW_FUNCTION: (NEW_ADDRESS, None),
                 ASSET_WRAPPER: (ASSET_WRAPPER_ADDRESS, "gpr")}
    original_machine = PowerPCMachine(dol, functions)
    candidate_machine = PowerPCMachine(dol, {FUNCTION: (ADDRESS, "gpr")}, elf=elf)
    # This direct-body candidate is linked at its original DOL address, so it
    # is intentionally excluded from the harness's normal 0x81xxxxxx check.
    candidate_machine.functions[NEW_FUNCTION] = (NEW_ADDRESS, None)
    candidate_machine.functions[ASSET_WRAPPER] = (candidate_machine.elf_symbols[ASSET_WRAPPER], "gpr")
    machines = [original_machine, candidate_machine]
    calls = [[], []]
    callback_calls = [[], []]
    for index, machine in enumerate(machines):
        machine.cpu.mem_write(HELPER, bytes.fromhex("4e800020"))
        machine.cpu.mem_write(NEW_HELPER, bytes.fromhex("4e800020"))
        machine.cpu.ctl_flush_tb()

        def trace_init(cpu, pc, size, user_data, output=calls[index],
                       callback_output=callback_calls[index]):
            if pc == HELPER:
                output.append(cpu.reg_read(UC_PPC_REG_3))
            elif pc == NEW_HELPER:
                callback_output.append((cpu.reg_read(UC_PPC_REG_3),
                                        cpu.reg_read(UC_PPC_REG_4)))

        machine.cpu.hook_add(UC_HOOK_CODE, trace_init)

    cases = []
    for result_value in RESULTS:
        pair = []
        for index, machine in enumerate(machines):
            machine.cpu.mem_write(HELPER, return_stub(result_value))
            machine.cpu.ctl_flush_tb()
            calls[index].clear()
            result = machine.call(FUNCTION)
            pair.append({
                "result": result,
                "arguments": list(calls[index]),
                "stack_pointer": machine.cpu.reg_read(UC_PPC_REG_1),
                "link_register": machine.cpu.reg_read(UC_PPC_REG_LR),
                "callee_saved_gprs": tuple(machine.cpu.reg_read(UC_PPC_REG_0 + reg)
                                             for reg in range(14, 32)),
            })
        if pair[0] != pair[1]:
            raise AssertionError(f"DOL/candidate states differ for helper result {result_value:#x}: {pair}")
        if pair[0]["arguments"] != [0]:
            raise AssertionError(f"initializer mode was not zero: {pair[0]}")
        if pair[0]["result"] != result_value or pair[0]["stack_pointer"] != 0x81FFF000:
            raise AssertionError(f"return or stack restoration differs: {pair[0]}")
        cases.append({"helper_result": result_value, "argument": 0, "return": pair[0]["result"]})

    forwarded_context = 0x81610000
    callback_results = []
    for index, machine in enumerate(machines):
        callback_calls[index].clear()
        machine.call(NEW_FUNCTION, forwarded_context)
        callback_results.append({
            "calls": list(callback_calls[index]),
            "stack_pointer": machine.cpu.reg_read(UC_PPC_REG_1),
            "link_register": machine.cpu.reg_read(UC_PPC_REG_LR),
            "callee_saved_gprs": tuple(machine.cpu.reg_read(UC_PPC_REG_0 + reg)
                                         for reg in range(14, 32)),
        })
    if callback_results[0] != callback_results[1]:
        raise AssertionError(f"DOL/candidate callback forwarding differs: {callback_results}")
    if callback_results[0]["calls"] != [(forwarded_context, NEW_CALLBACK)]:
        raise AssertionError(f"callback/context forwarding is incorrect: {callback_results[0]}")
    if callback_results[0]["stack_pointer"] != 0x81FFF000:
        raise AssertionError(f"wrapper did not restore the stack: {callback_results[0]}")

    asset_calls = [[], []]
    for index, machine in enumerate(machines):
        machine.cpu.mem_write(ASSET_HELPER, return_stub(0x5A37))
        machine.cpu.ctl_flush_tb()
        def trace_asset(cpu, pc, size, user_data, output=asset_calls[index]):
            if pc == ASSET_HELPER:
                output.append(cpu.reg_read(UC_PPC_REG_3))
        machine.cpu.hook_add(UC_HOOK_CODE, trace_asset)
    asset_results = []
    for machine in machines:
        asset_results.append({"result": machine.call(ASSET_WRAPPER),
                              "arguments": list(asset_calls[len(asset_results)]),
                              "stack_pointer": machine.cpu.reg_read(UC_PPC_REG_1),
                              "callee_saved_gprs": tuple(machine.cpu.reg_read(UC_PPC_REG_0 + reg)
                                                           for reg in range(14, 32))})
    if asset_results[0] != asset_results[1] or asset_results[0]["arguments"] != [0x800F7300]:
        raise AssertionError(f"asset wrapper DOL/candidate behavior differs: {asset_results}")

    sources = (
        "baserom.dol", "research/frontend_init_wrapper_candidates.cpp",
        "research/frontend_init_wrapper.ld", "tools/ppc_harness.py", "tools/dol.py",
        "tools/verify_frontend_init_wrapper.py",
    )
    report = {
        "status": "passed",
        "dol_sha1": hashlib.sha1(dol_path.read_bytes()).hexdigest(),
        "source_sha256": {path: sha256(ROOT / path) for path in sources},
        "elf_path": "build/research/frontend_init_wrapper_candidates.elf",
        "elf_sha256": sha256(elf),
        "per_function": {FUNCTION: len(cases), NEW_FUNCTION: 1, ASSET_WRAPPER: 1},
        "per_function_addresses": {FUNCTION: ADDRESS, NEW_FUNCTION: NEW_ADDRESS,
                                    ASSET_WRAPPER: ASSET_WRAPPER_ADDRESS},
        "cases": cases,
        "callback_case": {"context": forwarded_context, "callback": NEW_CALLBACK,
                          "calls": callback_results[0]["calls"]},
        "compiled_body_hex": candidate_body.hex(),
        "asset_wrapper_case": asset_results[0],
        "scope": "zero-mode initializer passes four result/ABI cases; func_800C7ED0 matches the DOL bytes and forwards context/callback exactly once; func_800AD234 forwards fixed asset-string pointer 0x800F7300 and helper return while preserving ABI state",
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({"status": report["status"], "functions": len(report["per_function"]),
                      "cases": len(cases), "report": str(REPORT)}, indent=2))


if __name__ == "__main__":
    main()
