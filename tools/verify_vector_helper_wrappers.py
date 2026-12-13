"""Verify the two small vector-state wrappers against their original DOL bodies."""
import hashlib
import json
import os
from pathlib import Path
import subprocess

from dol import Dol
from ppc_harness import ROOT, PowerPCMachine, load_default_tools
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import UC_PPC_REG_3

FUNCTIONS = {
    "func_800BF19C": (0x800BF19C, 0x800C01AC),
    "func_800BF1BC": (0x800BF1BC, 0x800C01D0),
}
NOARG_FUNCTIONS = {
    "PSR_BeforeMemoryFree": (0x800B84D8, 0x800B849C),
    "PSR_AfterMemoryFree": (0x800B84F8, 0x800B8304),
}
REPORT = ROOT / "build/research/vector-helper-wrappers-verification.json"
VI_WAIT = 0x80097A98
GX_DRAW_DONE = 0x800A58E4


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def compile_candidate():
    zig, linker = load_default_tools()
    out = ROOT / "build/research"
    out.mkdir(parents=True, exist_ok=True)
    source = ROOT / "research/engine_io_candidates.cpp"
    obj = out / "engine_io_candidates.o"
    elf = out / "engine_io_candidates.elf"
    env = os.environ.copy()
    for key, dirname in (("ZIG_GLOBAL_CACHE_DIR", "vector-wrapper-zig-global-cache"),
                         ("ZIG_LOCAL_CACHE_DIR", "vector-wrapper-zig-local-cache")):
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
    cmd = [
        str(linker), "-m", "elf32ppc", "-T", str(ROOT / "research/engine.ld"),
        "--unresolved-symbols=ignore-all",
    ]
    # Alias the actual external helper names to their pristine DOL addresses.
    cmd.extend(("--defsym=func_800C01AC=0x800C01AC",
                "--defsym=func_800C01D0=0x800C01D0",
                "--defsym=func_800B8304=0x800B8304", str(obj), "-o", str(elf)))
    cmd[-3:-3] = [f"--defsym=VIWaitForRetrace={VI_WAIT:#x}",
                  f"--defsym=GXDrawDone={GX_DRAW_DONE:#x}"]
    subprocess.run(cmd, cwd=ROOT, check=True)
    return elf


def hook_helpers(machine):
    calls = []
    all_helpers = (*FUNCTIONS.values(), *NOARG_FUNCTIONS.values())
    helper_addresses = {helper for _, helper in all_helpers if helper != 0x800B849C}
    for helper in helper_addresses:
        machine.cpu.mem_write(helper, bytes.fromhex("4e800020"))

    def on_call(cpu, address, size, user_data):
        if address in helper_addresses:
            calls.append((address, cpu.reg_read(UC_PPC_REG_3)))

    machine.cpu.hook_add(UC_HOOK_CODE, on_call)
    return calls


def hook_retrace_services(machine):
    events = []
    for address in (VI_WAIT, GX_DRAW_DONE):
        machine.cpu.mem_write(address, bytes.fromhex("4e800020"))

    def on_call(cpu, address, size, user_data):
        if address in (VI_WAIT, GX_DRAW_DONE):
            events.append(address)

    machine.cpu.hook_add(UC_HOOK_CODE, on_call)
    return events


def main():
    REPORT.write_text(json.dumps({"status": "not_verified"}, indent=2) + "\n")
    source = ROOT / "research/engine_io_candidates.cpp"
    linker_script = ROOT / "research/engine.ld"
    dol_path = ROOT / "baserom.dol"
    elf = compile_candidate()
    funcs = {name: (address, None) for name, (address, _) in
             (*FUNCTIONS.items(), *NOARG_FUNCTIONS.items())}
    dol = Dol(dol_path)
    original = PowerPCMachine(dol, funcs)
    candidate = PowerPCMachine(dol, funcs, elf=elf)
    original_calls = hook_helpers(original)
    candidate_calls = hook_helpers(candidate)
    vectors = (0x81610000, 0x81611000, 0x81612000)
    results = {}
    for name, (address, helper) in FUNCTIONS.items():
        for pointer in vectors:
            original_calls.clear()
            candidate_calls.clear()
            original.call(name, pointer)
            candidate.call(name, pointer)
            expected = [(helper, pointer)]
            assert original_calls == candidate_calls == expected, (name, pointer, original_calls, candidate_calls)
        results[name] = {"callee": f"0x{helper:08X}", "input_pointers": list(vectors),
                         "calls": len(vectors), "all_arguments_match": True}
    for name, (address, helper) in NOARG_FUNCTIONS.items():
        original_calls.clear()
        candidate_calls.clear()
        if name == "PSR_BeforeMemoryFree":
            original_events = hook_retrace_services(original)
            candidate_events = hook_retrace_services(candidate)
        original.call(name)
        candidate.call(name)
        if name == "PSR_BeforeMemoryFree":
            expected = [VI_WAIT, GX_DRAW_DONE, VI_WAIT] * 5
            assert original_events == candidate_events == expected
            results[name] = {"callee": "func_800B849C", "calls": 1,
                             "ordered_retrace_and_draw_calls_match": True,
                             "service_call_sequence": [f"0x{value:08X}" for value in expected]}
            continue
        assert len(original_calls) == len(candidate_calls) == 1
        assert original_calls[0][0] == candidate_calls[0][0] == helper
        assert original_calls[0][1] == candidate_calls[0][1]
        results[name] = {"callee": f"0x{helper:08X}", "calls": 1,
                         "all_arguments_match": True}
    report = {
        "status": "passed",
        "dol_sha1": hashlib.sha1(dol_path.read_bytes()).hexdigest(),
        "source_sha256": {"baserom.dol": sha256(dol_path),
                           "tools/verify_vector_helper_wrappers.py": sha256(Path(__file__)),
                           "research/engine_io_candidates.cpp": sha256(source),
                           "research/engine.ld": sha256(linker_script)},
        "elf_path": "build/research/engine_io_candidates.elf",
        "elf_sha256": sha256(elf),
        "per_function": {**{name: len(vectors) for name in FUNCTIONS},
                         **{name: 1 for name in NOARG_FUNCTIONS}},
        "results": results,
        "scope": "delegate target and pointer argument over three RAM locations, compare the PSR before-free wrapper's complete retrace/GX service trace through the recovered five-iteration helper, and verify the after-free wrapper delegation",
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
