"""Compare the four reconstructed non-debug file-server entries to the DOL."""
import hashlib
import json
import os
from pathlib import Path
import subprocess

from dol import Dol
from ppc_harness import ROOT, STOP, PowerPCMachine, load_default_tools
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import UC_PPC_REG_3

FUNCTIONS = {
    "func_8007F498": 0x8007F498,
    "func_8007F4A0": 0x8007F4A0,
    "func_8007F4A8": 0x8007F4A8,
    "func_8007F4B0": 0x8007F4B0,
    "func_800C7888": 0x800C7888,
    "func_800C78B8": 0x800C78B8,
    "func_800C78D8": 0x800C78D8,
}
OS_REPORT = 0x8008A9B4
MESSAGE = 0x80183C91
REPORT = ROOT / "build/research/file-server-verification.json"


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def compile_candidate():
    zig, linker = load_default_tools()
    out = ROOT / "build/research"
    out.mkdir(parents=True, exist_ok=True)
    source = ROOT / "research/os_register_candidates.cpp"
    obj = out / "os_register_candidates.o"
    elf = out / "os_register_candidates.elf"
    env = os.environ.copy()
    for key, dirname in (("ZIG_GLOBAL_CACHE_DIR", "file-server-zig-global-cache"),
                         ("ZIG_LOCAL_CACHE_DIR", "file-server-zig-local-cache")):
        cache = ROOT / "build" / dirname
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
        "--defsym=OSReport=0x8008A9B4",
        "--defsym=PPCMfhid0=0x800883D0",
        "--defsym=PPCMthid0=0x800883D8", str(obj), "-o", str(elf),
    ], cwd=ROOT, check=True)
    return elf


def observe_report_calls(machine):
    calls = []

    def on_call(cpu, address, size, user_data):
        if address == OS_REPORT:
            calls.append(cpu.reg_read(UC_PPC_REG_3))

    machine.cpu.mem_write(OS_REPORT, bytes.fromhex("4e800020"))
    machine.cpu.hook_add(UC_HOOK_CODE, on_call)
    return calls


def main():
    REPORT.write_text(json.dumps({"status": "not_verified"}, indent=2) + "\n")
    dol_path = ROOT / "baserom.dol"
    source_path = ROOT / "research/os_register_candidates.cpp"
    linker_path = ROOT / "research/engine.ld"
    elf = compile_candidate()
    dol = Dol(dol_path)
    funcs = {name: (address, "gpr") for name, address in FUNCTIONS.items()}
    original = PowerPCMachine(dol, funcs)
    candidate = PowerPCMachine(dol, funcs, elf=elf)
    original_calls = observe_report_calls(original)
    candidate_calls = observe_report_calls(candidate)
    expected_message = b"File server function not available in non debug mode"
    message = bytes(original.cpu.mem_read(MESSAGE, len(expected_message)))
    assert message == expected_message, (message, expected_message)

    rows = {}
    for name in FUNCTIONS:
        original_calls.clear()
        candidate_calls.clear()
        original_return = original.call(name, instruction_budget=5000)
        candidate_return = candidate.call(name, instruction_budget=5000)
        assert original_return == candidate_return == 0xFFFFFFFF, (name, original_return, candidate_return)
        assert original_calls == candidate_calls == [MESSAGE], (name, original_calls, candidate_calls)
        rows[name] = {"return": original_return, "report_arguments": original_calls, "calls": 1}

    report = {
        "status": "passed",
        "dol_sha1": hashlib.sha1(dol_path.read_bytes()).hexdigest(),
        "source_sha256": {"baserom.dol": sha256(dol_path),
                           "tools/verify_file_server_stubs.py": sha256(Path(__file__)),
                           "research/os_register_candidates.cpp": sha256(source_path),
                           "research/engine.ld": sha256(linker_path)},
        "elf_path": "build/research/os_register_candidates.elf",
        "elf_sha256": sha256(elf),
        "osreport_address": f"0x{OS_REPORT:08X}",
        "message_address": f"0x{MESSAGE:08X}",
        "per_function": {name: row["calls"] for name, row in rows.items()},
        "results": rows,
        "scope": "return value and fixed OSReport message argument on original and compiled candidate, including widget wrappers forwarding to the shared file-server stubs",
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
