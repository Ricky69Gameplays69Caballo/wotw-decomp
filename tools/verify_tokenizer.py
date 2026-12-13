"""Differentially verify the stateful tokenizer against the pristine DOL."""
import hashlib
import json
import os
import subprocess
import struct
from pathlib import Path

from dol import Dol
from ppc_harness import ROOT, PowerPCMachine, load_default_tools

NAME = "func_80082D38"
ADDRESS = 0x80082D38
REPORT = ROOT / "build/research/tokenizer-verification.json"
INPUT = 0x81640000
SEPARATORS = 0x81641000
SAVE_POSITION = 0x81642000
BUFFER_SIZE = 128


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def build_candidate():
    zig, linker = load_default_tools()
    out = ROOT / "build/research"
    out.mkdir(parents=True, exist_ok=True)
    env = os.environ.copy()
    for key, name in (("ZIG_GLOBAL_CACHE_DIR", "tokenizer-zig-global"),
                      ("ZIG_LOCAL_CACHE_DIR", "tokenizer-zig-local")):
        cache = ROOT / "build" / name
        cache.mkdir(parents=True, exist_ok=True)
        env[key] = str(cache)
    source = ROOT / "research/engine_io_candidates.cpp"
    obj = out / "engine_io_tokenizer.o"
    subprocess.run([
        str(zig), "c++", "-target", "powerpc-freestanding-none", "-O2",
        "-ffreestanding", "-fno-exceptions", "-fno-rtti", "-fno-stack-protector",
        "-ffp-contract=off", "-fno-vectorize", "-fno-slp-vectorize", "-fno-pic",
        "-ffunction-sections", "-nostdlib", "-I", str(ROOT), "-I", str(ROOT / "include"),
        "-c", str(source), "-o", str(obj),
    ], cwd=ROOT, env=env, check=True)
    elf = out / "tokenizer.elf"
    subprocess.run([
        str(linker), "-m", "elf32ppc", "-T", str(ROOT / "research/tokenizer.ld"),
        "--gc-sections", "-u", NAME, str(obj), "-o", str(elf),
    ], cwd=ROOT, check=True)
    return elf


def write_case(machine, text, separators, initial_save):
    text_bytes = text + b"\x00"
    separators_bytes = separators + b"\x00"
    machine.cpu.mem_write(INPUT, text_bytes.ljust(BUFFER_SIZE, b"\xA5"))
    machine.cpu.mem_write(SEPARATORS, separators_bytes)
    machine.cpu.mem_write(SAVE_POSITION, struct.pack(">I", initial_save))


def read_state(machine):
    buffer = bytes(machine.cpu.mem_read(INPUT, BUFFER_SIZE))
    saved = struct.unpack(">I", bytes(machine.cpu.mem_read(SAVE_POSITION, 4)))[0]
    return buffer, saved


def main():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(json.dumps({"status": "not_verified"}, indent=2) + "\n")
    candidate_elf = build_candidate()
    dol_path = ROOT / "baserom.dol"
    dol = Dol(dol_path)
    functions = {NAME: (ADDRESS, "gpr")}
    original = PowerPCMachine(dol, functions)
    candidate = PowerPCMachine(dol, functions, elf=candidate_elf,
                               use_original_symbols=True)

    scenarios = [
        (b"alpha,beta,,gamma,", b",", 6),
        (b"::one:::two::", b":", 6),
        (b"plain", b"", 2),
        (b",,,", b",", 2),
        (b"abc", b"b", 3),
        (b"a;b|c,,d", b",;|", 6),
        (b"\x80A\xffB\x80", b"\xff", 4),
    ]
    comparisons = []
    for text, separators, calls in scenarios:
        for machine in (original, candidate):
            write_case(machine, text, separators, 0x81234567)
        for call_index in range(calls):
            results = []
            states = []
            for machine in (original, candidate):
                pointer = INPUT if call_index == 0 else 0
                result = machine.call(NAME, pointer, SEPARATORS, SAVE_POSITION)
                results.append(result)
                states.append(read_state(machine))
            if results[0] != results[1] or states[0] != states[1]:
                raise AssertionError({
                    "text": text.hex(), "separators": separators.hex(),
                    "call": call_index, "original_result": results[0],
                    "candidate_result": results[1],
                    "original_state": [states[0][0].hex(), states[0][1]],
                    "candidate_state": [states[1][0].hex(), states[1][1]],
                })
            comparisons.append({
                "input": text.hex(), "separators": separators.hex(),
                "call": call_index, "result": results[0],
                "save_position": states[0][1],
            })

    # A null input resumes saved state; a null saved state must terminate.
    for machine in (original, candidate):
        write_case(machine, b"unused", b",", 0)
    null_results = [machine.call(NAME, 0, SEPARATORS, SAVE_POSITION)
                    for machine in (original, candidate)]
    null_states = [read_state(machine) for machine in (original, candidate)]
    assert null_results == [0, 0] and null_states[0] == null_states[1]
    comparisons.append({"input": None, "save_position": 0,
                        "result": null_results[0]})

    source_files = (
        "baserom.dol", "research/engine_io_candidates.cpp",
        "research/tokenizer.ld", "tools/verify_tokenizer.py",
        "tools/ppc_harness.py", "tools/dol.py", "tools/verify_tokenizer.py",
    )
    report = {
        "status": "passed",
        "dol_sha1": dol.sha1,
        "source_sha256": {path: sha256(ROOT / path) for path in source_files},
        "elf_path": "build/research/tokenizer.elf",
        "elf_sha256": sha256(candidate_elf),
        "per_function": {NAME: len(comparisons)},
        "per_function_addresses": {NAME: ADDRESS},
        "comparisons": comparisons,
        "scope": "original and C candidate agree on returned token pointers, all input-buffer mutations, and saved continuation pointers across separators, empty input, full delimiter runs, end-of-input, multibyte signed chars, and stateful continuation calls",
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({"status": report["status"], "function": NAME,
                      "comparisons": len(comparisons),
                      "report": str(REPORT)}, indent=2))


if __name__ == "__main__":
    main()
