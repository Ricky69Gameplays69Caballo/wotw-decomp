"""Differentially check current-object queue dispatch and cursor advancement."""
import hashlib
import json
import os
import struct
import subprocess

from dol import Dol
from ppc_harness import ROOT, PowerPCMachine, load_default_tools

NAME, ADDRESS = "func_8000A3E4", 0x8000A3E4
QUEUE, TABLE, ITEM, DISPATCH = 0x816A0000, 0x816A1000, 0x816A2000, 0x816A3000
GAME_GLOBAL, GAME, STATE, CALLBACK, RECORDER = (
    0x801A5B44, 0x81700000, 0x81740000, 0x81810000, 0x81820000)
REPORT = ROOT / "build/research/object-queue-advance-verification.json"


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def build_candidate():
    zig, linker = load_default_tools()
    out = ROOT / "build/research"
    out.mkdir(parents=True, exist_ok=True)
    env = os.environ.copy()
    for key, name in (("ZIG_GLOBAL_CACHE_DIR", "object-queue-zig-global"),
                      ("ZIG_LOCAL_CACHE_DIR", "object-queue-zig-local")):
        cache = ROOT / "build" / name
        cache.mkdir(parents=True, exist_ok=True)
        env[key] = str(cache)
    source = ROOT / "research/object_queue_advance_candidates.cpp"
    obj, elf = out / "object_queue_advance.o", out / "object_queue_advance.elf"
    subprocess.run([
        str(zig), "c++", "-target", "powerpc-freestanding-none", "-O2",
        "-ffreestanding", "-fno-exceptions", "-fno-rtti", "-fno-stack-protector",
        "-fno-pic", "-ffunction-sections", "-nostdlib", "-c", str(source),
        "-o", str(obj),
    ], cwd=ROOT, env=env, check=True)
    subprocess.run([
        str(linker), "-m", "elf32ppc", "-T", str(ROOT / "research/object_queue_advance.ld"),
        "--gc-sections", "-u", NAME, str(obj), "-o", str(elf),
    ], cwd=ROOT, check=True)
    return elf


def install_callback(machine):
    words = (0x3CC08182, 0x60C60000, 0x90660000,
             0x90860004, 0x4E800020)
    machine.cpu.mem_write(CALLBACK, struct.pack(">5I", *words))


def prepare(machine, index, count, seed, offset):
    machine.cpu.mem_write(QUEUE, bytes(0x20))
    machine.cpu.mem_write(QUEUE, bytes((index & 0xFF, count & 0xFF)))
    machine.cpu.mem_write(QUEUE + 4, TABLE.to_bytes(4, "big"))
    machine.cpu.mem_write(TABLE, bytes(0x40))
    machine.cpu.mem_write(TABLE + index * 4, ITEM.to_bytes(4, "big"))
    machine.cpu.mem_write(ITEM, bytes(0x80))
    argument = (0xA21F0043 ^ (seed * 0x1020304)) & 0xFFFFFFFF
    machine.cpu.mem_write(ITEM, argument.to_bytes(4, "big"))
    machine.cpu.mem_write(ITEM + 0x10, DISPATCH.to_bytes(4, "big"))
    machine.cpu.mem_write(DISPATCH, bytes(0x30))
    machine.cpu.mem_write(DISPATCH + 0x18, (offset & 0xFFFF).to_bytes(2, "big"))
    machine.cpu.mem_write(DISPATCH + 0x1C, CALLBACK.to_bytes(4, "big"))
    machine.cpu.mem_write(GAME_GLOBAL, GAME.to_bytes(4, "big"))
    machine.cpu.mem_write(GAME + 0x518, STATE.to_bytes(4, "big"))
    machine.cpu.mem_write(STATE, bytes(0x500))
    initial_count = (0x7D + seed * 17) & 0xFF
    machine.cpu.mem_write(STATE + 0x433, bytes((initial_count,)))
    machine.cpu.mem_write(RECORDER, bytes(8))
    install_callback(machine)
    return argument, initial_count


def main():
    elf = build_candidate()
    dol = Dol(ROOT / "baserom.dol")
    functions = {NAME: (ADDRESS, None)}
    original = PowerPCMachine(dol, functions)
    candidate = PowerPCMachine(dol, functions, elf=elf, use_original_symbols=False)
    cases = []
    for index, count in ((0, 0), (0, 1), (1, 1), (1, 3),
                         (2, 3), (3, 3), (4, 2)):
        for seed, offset in enumerate((-8, 0, 0x24)):
            prepared = [prepare(machine, index, count, seed, offset)
                        for machine in (original, candidate)]
            for machine in (original, candidate):
                machine.call(NAME, QUEUE)
            snapshots = []
            for machine in (original, candidate):
                cursor = machine.cpu.mem_read(QUEUE, 1)[0]
                processed = machine.cpu.mem_read(STATE + 0x433, 1)[0]
                callback = tuple(int.from_bytes(machine.cpu.mem_read(RECORDER + i * 4, 4), "big")
                                 for i in range(2))
                snapshots.append((cursor, processed, callback))
            valid = index < count
            expected = ((index + 1) & 0xFF,
                        (prepared[0][1] + 1) & 0xFF,
                        ((ITEM + offset) & 0xFFFFFFFF, prepared[0][0])) if valid else (
                        index, prepared[0][1], (0, 0))
            if snapshots != [expected, expected]:
                raise AssertionError({"index": index, "count": count, "seed": seed,
                                      "offset": offset, "observed": snapshots,
                                      "expected": expected})
            cases.append({"index": index, "count": count, "seed": seed,
                          "callback_offset": offset, "dispatched": valid})

    files = ("baserom.dol", "research/object_queue_advance_candidates.cpp",
             "research/object_queue_advance.ld", "tools/verify_object_queue_advance.py",
             "tools/ppc_harness.py", "tools/dol.py")
    report = {
        "status": "passed", "dol_sha1": dol.sha1,
        "source_sha256": {path: sha256(ROOT / path) for path in files},
        "elf_path": "build/research/object_queue_advance.elf", "elf_sha256": sha256(elf),
        "per_function": {NAME: len(cases)}, "per_function_addresses": {NAME: ADDRESS},
        "cases": cases,
        "scope": "Original and C candidate matched 21 cases over valid/empty/exhausted queue indices, varied callback object offsets and callback arguments. The per-object virtual callback is replaced by the same recorder in both executions.",
    }
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({"status": "passed", "function": NAME,
                      "comparisons": len(cases), "report": str(REPORT)}, indent=2))


if __name__ == "__main__":
    main()
