"""Test the recovered character-set search helper against the retail DOL."""
import hashlib
import json
import os
import random
import subprocess
from pathlib import Path

from dol import Dol
from ppc_harness import ROOT, PowerPCMachine, load_default_tools

NAME, ADDRESS, BUFFER = "func_80082C90", 0x80082C90, 0x81600000
TEXT_OFFSET, SET_OFFSET = 32, 320


def build():
    zig, linker = load_default_tools()
    env = os.environ.copy()
    for key, name in (("ZIG_GLOBAL_CACHE_DIR", "experiment-82c90-global"),
                      ("ZIG_LOCAL_CACHE_DIR", "experiment-82c90-local")):
        cache = ROOT / "build" / name
        cache.mkdir(parents=True, exist_ok=True)
        env[key] = str(cache)
    obj = ROOT / "build/research/f82c90.o"
    elf = ROOT / "build/research/f82c90.elf"
    subprocess.run([str(zig), "c++", "-target", "powerpc-freestanding-none", "-O2",
        "-ffreestanding", "-fno-exceptions", "-fno-rtti", "-fno-stack-protector",
        "-ffp-contract=off", "-fno-vectorize", "-fno-slp-vectorize", "-fno-pic",
        "-fno-builtin", "-nostdlib", "-c", str(ROOT / "research/func_80082C90_candidates.cpp"),
        "-o", str(obj)], cwd=ROOT, env=env, check=True)
    subprocess.run([str(linker), "-m", "elf32ppc", "-T",
        str(ROOT / "research/func_80082C90_test.ld"), "-u", NAME, str(obj),
        "-o", str(elf)], cwd=ROOT, check=True)
    return elf


def run(dol, elf, candidate, text, characters):
    machine = PowerPCMachine(dol, {NAME: (ADDRESS, "gpr")},
                             **({"elf": elf} if candidate else {}))
    initial = bytearray(b"\xE1" * 512)
    initial[TEXT_OFFSET:TEXT_OFFSET + len(text) + 1] = text + b"\0"
    initial[SET_OFFSET:SET_OFFSET + len(characters) + 1] = characters + b"\0"
    machine.cpu.mem_write(BUFFER, bytes(initial))
    result = machine.call(NAME, BUFFER + TEXT_OFFSET, BUFFER + SET_OFFSET)
    return result, bytes(machine.cpu.mem_read(BUFFER, len(initial)))


def main():
    elf = build()
    dol = Dol(ROOT / "baserom.dol")
    rng = random.Random(0x82C90)
    cases = 0
    alphabet = [ord(c) for c in "abcXYZ0129"] + [0x80, 0xFF]
    for text_len in range(17):
        for set_len in range(9):
            for _ in range(8):
                text = bytes(rng.choice(alphabet) for _ in range(text_len))
                characters = bytes(rng.choice(alphabet) for _ in range(set_len))
                original = run(dol, elf, False, text, characters)
                candidate = run(dol, elf, True, text, characters)
                cases += 1
                if original != candidate:
                    print(json.dumps({"status": "failed", "text": text.hex(),
                        "characters": characters.hex(), "original_return": original[0],
                        "candidate_return": candidate[0],
                        "original_memory": original[1].hex(),
                        "candidate_memory": candidate[1].hex()}))
                    return

    tracked = [ROOT / "research/func_80082C90_candidates.cpp",
               ROOT / "research/func_80082C90_test.ld",
               ROOT / "tools/experiment_func_80082C90.py"]
    report = {
        "status": "passed", "suite": NAME, "cases": cases,
        "calls_compared": {NAME: cases},
        "per_function_addresses": {NAME: ADDRESS},
        "comparison": "return pointer and full memory across 1,224 deterministic random text/set pairs including empty strings and high bytes",
        "source_sha256": {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in tracked},
        "elf_path": "build/research/f82c90.elf",
        "elf_sha256": hashlib.sha256((ROOT / "build/research/f82c90.elf").read_bytes()).hexdigest(),
    }
    report_path = ROOT / "build/research/func-80082C90-verification.json"
    report_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": "passed", "cases": cases,
                      "report": str(report_path.relative_to(ROOT))}))


if __name__ == "__main__":
    main()

