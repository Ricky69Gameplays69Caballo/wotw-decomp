"""Compare the PSR retrace/drain loop with the original DOL."""
import hashlib
import json
import os
from pathlib import Path
import subprocess

from dol import Dol
from ppc_harness import ROOT, PowerPCMachine, STOP, load_default_tools
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import UC_PPC_REG_1, UC_PPC_REG_LR, UC_PPC_REG_0

NAME = "func_800B849C"
ADDRESS = 0x800B849C
VI_WAIT = 0x80097A98
GX_DRAW_DONE = 0x800A58E4
REPORT = ROOT / "build/research/psr-retrace-drain-verification.json"
SOURCE = ROOT / "research/engine_io_candidates.cpp"
LINKER_SCRIPT = ROOT / "research/engine.ld"
DOL_PATH = ROOT / "baserom.dol"


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def build_candidate():
    zig, linker = load_default_tools()
    out = ROOT / "build/research"
    out.mkdir(parents=True, exist_ok=True)
    obj = out / "engine_io_psr_retrace.o"
    elf = out / "psr_retrace_drain.elf"
    env = os.environ.copy()
    for key, name in (("ZIG_GLOBAL_CACHE_DIR", "psr-retrace-zig-global"),
                      ("ZIG_LOCAL_CACHE_DIR", "psr-retrace-zig-local")):
        cache = ROOT / "build" / name
        cache.mkdir(parents=True, exist_ok=True)
        env[key] = str(cache)
    compile_cmd = [str(zig), "c++", "-target", "powerpc-freestanding-none", "-O2",
                   "-ffreestanding", "-fno-exceptions", "-fno-rtti",
                   "-fno-stack-protector", "-ffp-contract=off", "-fno-vectorize",
                   "-fno-slp-vectorize", "-fno-pic", "-ffunction-sections",
                   "-nostdlib", "-I", str(ROOT), "-I", str(ROOT / "include"),
                   "-c", str(SOURCE), "-o", str(obj)]
    link_cmd = [str(linker), "-m", "elf32ppc", "-T", str(LINKER_SCRIPT),
                "--gc-sections", "-u", NAME,
                f"--defsym=VIWaitForRetrace={VI_WAIT:#x}",
                f"--defsym=GXDrawDone={GX_DRAW_DONE:#x}",
                str(obj), "-o", str(elf)]
    subprocess.run(compile_cmd, cwd=ROOT, env=env, check=True)
    subprocess.run(link_cmd, cwd=ROOT, env=env, check=True)
    versions = {
        "zig": subprocess.check_output([str(zig), "version"], text=True).strip(),
        "linker": subprocess.check_output([str(linker), "--version"], text=True).splitlines()[0],
    }
    return obj, elf, compile_cmd, link_cmd, versions


def install_service_hooks(machine):
    events = []
    for address in (VI_WAIT, GX_DRAW_DONE):
        machine.cpu.mem_write(address, bytes.fromhex("4e800020"))

    def on_service(cpu, address, size, user_data):
        if address in (VI_WAIT, GX_DRAW_DONE):
            events.append(address)

    machine.cpu.hook_add(UC_HOOK_CODE, on_service)
    entry = machine.symbols[NAME]

    def seed_abi_registers(cpu, address, size, user_data):
        if address == entry:
            for register in range(14, 32):
                cpu.reg_write(UC_PPC_REG_0 + register, 0xA5000000 | register)

    machine.cpu.hook_add(UC_HOOK_CODE, seed_abi_registers, begin=entry, end=entry)
    return events


def main():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(json.dumps({"status": "not_verified"}, indent=2) + "\n")
    obj, elf, compile_cmd, link_cmd, versions = build_candidate()
    dol = Dol(DOL_PATH)
    functions = {NAME: (ADDRESS, None)}
    original = PowerPCMachine(dol, functions)
    candidate = PowerPCMachine(dol, functions, elf=elf)
    original_events = install_service_hooks(original)
    candidate_events = install_service_hooks(candidate)
    original.call(NAME, instruction_budget=10000)
    candidate.call(NAME, instruction_budget=10000)
    expected = [VI_WAIT, GX_DRAW_DONE, VI_WAIT] * 5
    assert original_events == expected, original_events
    assert candidate_events == expected, candidate_events
    preserved = [UC_PPC_REG_0 + r for r in range(14, 32)]
    register_result = {
        "stack_pointer_matches_entry": (
            original.cpu.reg_read(UC_PPC_REG_1) == candidate.cpu.reg_read(UC_PPC_REG_1) == 0x81FFF000),
        "link_register_matches_stop": (
            original.cpu.reg_read(UC_PPC_REG_LR) == candidate.cpu.reg_read(UC_PPC_REG_LR) == STOP),
        "nonvolatile_gprs_match": all(
            original.cpu.reg_read(r) == candidate.cpu.reg_read(r) for r in preserved),
    }
    assert all(register_result.values()), register_result
    report = {
        "status": "passed",
        "dol_sha1": dol.sha1,
        "source_sha256": {
            "baserom.dol": sha256(DOL_PATH),
            "research/engine_io_candidates.cpp": sha256(SOURCE),
            "research/engine.ld": sha256(LINKER_SCRIPT),
            "tools/verify_psr_retrace_drain.py": sha256(Path(__file__)),
        },
        "object_path": str(obj.relative_to(ROOT)).replace("\\", "/"),
        "object_sha256": sha256(obj),
        "elf_path": str(elf.relative_to(ROOT)).replace("\\", "/"),
        "elf_sha256": sha256(elf),
        "per_function": {NAME: 1},
        "per_function_addresses": {NAME: ADDRESS},
        "service_calls_per_run": {"VIWaitForRetrace": 10, "GXDrawDone": 5},
        "ordered_service_trace_matches": True,
        "register_result": register_result,
        "dependency_doubles": {
            "VIWaitForRetrace": {"address": f"0x{VI_WAIT:08X}", "behavior": "return-only SDK service double"},
            "GXDrawDone": {"address": f"0x{GX_DRAW_DONE:08X}", "behavior": "return-only SDK service double"},
        },
        "compile_command": compile_cmd,
        "link_command": link_cmd,
        "tool_versions": versions,
        "scope": "One original-versus-C execution compares the exact five-iteration VI/GX call order, call counts, stack restoration, LR restoration, and preserved GPRs. The Nintendo SDK service internals and real hardware timing are outside this recovered game routine.",
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({"status": report["status"], "per_function": report["per_function"],
                      "register_result": register_result, "report": str(REPORT)}, indent=2))


if __name__ == "__main__":
    main()
