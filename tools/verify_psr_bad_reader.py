"""Compare the C BAD-reader entry with its original DOL call contract."""
import hashlib
import json
import os
from pathlib import Path
import subprocess

from dol import Dol
from ppc_harness import ROOT, PowerPCMachine, load_default_tools, STOP, STACK
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_4, UC_PPC_REG_5, UC_PPC_REG_6

FUNCTIONS = {"PSR_ReadBAD": (0x800AE250, 0x800AE230),
             "PSR_ReadGDS": (0x800B269C, 0x800B2958),
             "func_800B26C4": (0x800B26C4, 0x800B2958)}
FORWARDER = 0x800AE230
CALLBACK = 0x80012345
REPORT = ROOT / "build/research/psr-bad-reader-verification.json"


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def compile_candidate():
    zig, linker = load_default_tools()
    out = ROOT / "build/research"
    out.mkdir(parents=True, exist_ok=True)
    source = ROOT / "research/resource_reader_candidates.cpp"
    obj = out / "resource_reader_candidates.o"
    elf = out / "resource_reader_candidates.elf"
    env = os.environ.copy()
    for key, name in (("ZIG_GLOBAL_CACHE_DIR", "psr-bad-zig-global"),
                      ("ZIG_LOCAL_CACHE_DIR", "psr-bad-zig-local")):
        cache = ROOT / "build" / name
        cache.mkdir(parents=True, exist_ok=True)
        env[key] = str(cache)
    subprocess.run([
        str(zig), "c++", "-target", "powerpc-freestanding-none", "-O2",
        "-ffreestanding", "-fno-exceptions", "-fno-rtti", "-fno-stack-protector",
        "-ffp-contract=off", "-fno-vectorize", "-fno-slp-vectorize", "-fno-pic",
        "-nostdlib", "-I", str(ROOT), "-I", str(ROOT / "include"),
        "-c", str(source), "-o", str(obj),
    ], cwd=ROOT, env=env, check=True)
    subprocess.run([
        str(linker), "-m", "elf32ppc", "-T", str(ROOT / "research/engine.ld"),
        "--unresolved-symbols=ignore-all", f"--defsym=func_800AE230=0x{FORWARDER:X}",
        "--defsym=func_800B2958=0x800B2958",
        str(obj), "-o", str(elf),
    ], cwd=ROOT, check=True)
    return elf


def main():
    REPORT.write_text(json.dumps({"status": "not_verified"}, indent=2) + "\n")
    dol_path = ROOT / "baserom.dol"
    source = ROOT / "research/resource_reader_candidates.cpp"
    linker_script = ROOT / "research/engine.ld"
    elf = compile_candidate()
    functions = {name: (address, None) for name, (address, _) in FUNCTIONS.items()}
    dol = Dol(dol_path)
    machines = [PowerPCMachine(dol, functions), PowerPCMachine(dol, functions, elf=elf)]
    traces = [{name: [] for name in FUNCTIONS} for _ in machines]
    test_cases = {
        "PSR_ReadBAD": ((0x81610000, CALLBACK), (0x81612000, CALLBACK),
                        (0x81614000, CALLBACK), (0x81616000, CALLBACK)),
        "PSR_ReadGDS": ((0x81610000, CALLBACK), (0x81612000, CALLBACK),
                        (0x81614000, CALLBACK), (0x81616000, CALLBACK)),
        "func_800B26C4": ((0x81610000, CALLBACK, 0), (0x81612000, CALLBACK, 1),
                          (0x81614000, CALLBACK, 0x1234), (0x81616000, CALLBACK, 0xFFFFFFFF)),
    }
    for index, machine in enumerate(machines):
        helpers = {helper for _, helper in FUNCTIONS.values()}
        for helper in helpers:
            machine.cpu.mem_write(helper, bytes.fromhex("4e800020"))
        targets = {name: machine.symbols[name] for name in FUNCTIONS}

        def observe(cpu, pc, size, user_data, slot=index, entries=targets, slot_machine=machine):
            for function, entry in entries.items():
                if pc == entry:
                    if function != "func_800B26C4":
                        cpu.reg_write(UC_PPC_REG_5, 0xDEADBEEF)
                    cpu.reg_write(UC_PPC_REG_6, 0x76543210)
            for function, (_address, helper) in FUNCTIONS.items():
                if pc == helper:
                    traces[slot][function].append(tuple(cpu.reg_read(reg) for reg in
                                                        (UC_PPC_REG_3, UC_PPC_REG_4, UC_PPC_REG_5, UC_PPC_REG_6)))

        machine.cpu.hook_add(UC_HOOK_CODE, observe)

    outcomes = {name: [] for name in FUNCTIONS}
    for function, cases in test_cases.items():
        _address, helper = FUNCTIONS[function]
        for arguments in cases:
            object_pointer, callback = arguments[:2]
            per_machine = []
            for slot, machine in enumerate(machines):
                traces[slot][function].clear()
                machine.call(function, *arguments)
                call = traces[slot][function][-1]
                final = (machine.cpu.reg_read(UC_PPC_REG_3), machine.cpu.reg_read(UC_PPC_REG_4),
                         machine.cpu.reg_read(UC_PPC_REG_1))
                per_machine.append((call, final))
            if function == "PSR_ReadBAD":
                expected_call = (object_pointer, callback, 0, 0x76543210)
            elif function == "PSR_ReadGDS":
                expected_call = (object_pointer, callback, 0, 0)
            else:
                expected_call = (object_pointer, callback, arguments[2], 0)
            assert per_machine[0][0] == per_machine[1][0] == expected_call, (function, per_machine)
            assert per_machine[0][1] == per_machine[1][1] == (object_pointer, callback, STACK), (function, per_machine)
            outcomes[function].append({"input_arguments": list(arguments),
                                       "forwarded_arguments": list(per_machine[1][0]),
                                       "stack_restored": per_machine[1][1][2] == STACK})

    report = {
        "status": "passed",
        "dol_sha1": hashlib.sha1(dol_path.read_bytes()).hexdigest(),
        "source_sha256": {"baserom.dol": sha256(dol_path),
                           "research/resource_reader_candidates.cpp": sha256(source),
                           "research/engine.ld": sha256(linker_script),
                           "tools/verify_psr_bad_reader.py": sha256(Path(__file__)),
                           "tools/ppc_harness.py": sha256(ROOT / "tools/ppc_harness.py"),
                           "tools/dol.py": sha256(ROOT / "tools/dol.py")},
        "elf_path": "build/research/resource_reader_candidates.elf",
        "elf_sha256": sha256(elf),
        "per_function": {name: len(cases) for name, cases in outcomes.items()},
        "per_function_addresses": {name: address for name, (address, _) in FUNCTIONS.items()},
        "cases": outcomes,
        "scope": "compares BAD and GDS parser-helper arguments, cleared optional flags, caller-selected GDS mode, return registers and restored stack across pointer/mode fixtures; shared parser bodies intercepted equally in original and candidate",
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({"status": report["status"], "cases": {name: len(cases) for name, cases in outcomes.items()}, "report": str(REPORT)}, indent=2))


if __name__ == "__main__":
    main()
