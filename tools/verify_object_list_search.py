"""Differentially verify case-insensitive list searches and method dispatch."""
import hashlib
import json
import os
import struct
import subprocess

from dol import Dol
from ppc_harness import ROOT, PowerPCMachine, load_default_tools

FUNCTIONS = {
    "func_8000A28C": (0x8000A28C, 0x20, 0x24),
    "func_8000A338": (0x8000A338, 0x28, 0x2C),
    "func_8000A1FC": (0x8000A1FC, None, None),
}
COMPARE = 0x80082908
LIST, TABLE, ENTRY_BASE, DISPATCH_BASE = 0x816A0000, 0x816A1000, 0x816B0000, 0x816C0000
KEY, STRINGS, CALLBACK, RECORDER = 0x816D0000, 0x816D1000, 0x81810000, 0x81820000
REPORT = ROOT / "build/research/object-list-search-verification.json"


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def build_candidate():
    zig, linker = load_default_tools()
    out = ROOT / "build/research"
    out.mkdir(parents=True, exist_ok=True)
    env = os.environ.copy()
    for key, name in (("ZIG_GLOBAL_CACHE_DIR", "object-list-search-zig-global"),
                      ("ZIG_LOCAL_CACHE_DIR", "object-list-search-zig-local")):
        cache = ROOT / "build" / name
        cache.mkdir(parents=True, exist_ok=True)
        env[key] = str(cache)
    source = ROOT / "research/object_list_search_candidates.cpp"
    obj, elf = out / "object_list_search.o", out / "object_list_search.elf"
    subprocess.run([
        str(zig), "c++", "-target", "powerpc-freestanding-none", "-O2",
        "-ffreestanding", "-fno-exceptions", "-fno-rtti", "-fno-stack-protector",
        "-fno-pic", "-ffunction-sections", "-nostdlib", "-c", str(source),
        "-o", str(obj),
    ], cwd=ROOT, env=env, check=True)
    subprocess.run([
        str(linker), "-m", "elf32ppc", "-T", str(ROOT / "research/object_list_search.ld"),
        "--gc-sections", "-u", "func_8000A28C", "-u", "func_8000A338",
        "-u", "func_8000A1FC",
        str(obj), "-o", str(elf),
    ], cwd=ROOT, check=True)
    return elf


def install_callback(machine):
    # Capture this/argument and return the fixture result from RECORDER+8.
    words = (0x3CC08182, 0x60C60000, 0x90660000, 0x90860004,
             0x80660008, 0x4E800020)
    machine.cpu.mem_write(CALLBACK, struct.pack(">6I", *words))


def write_string(machine, address, value):
    machine.cpu.mem_write(address, value.encode("ascii") + b"\0")


def prepare(machine, function, entries, key, match_index, match_valid,
            callback_result, argument, seed):
    machine.cpu.mem_write(LIST, bytes(0x20))
    machine.cpu.mem_write(LIST + 1, bytes((len(entries),)))
    machine.cpu.mem_write(LIST + 4, TABLE.to_bytes(4, "big"))
    machine.cpu.mem_write(TABLE, bytes(0x100))
    write_string(machine, KEY, key)
    machine.cpu.mem_write(RECORDER, bytes(12))
    machine.cpu.mem_write(RECORDER + 8, callback_result.to_bytes(4, "big"))
    for index, value in enumerate(entries):
        entry = ENTRY_BASE + index * 0x100
        dispatch = DISPATCH_BASE + index * 0x80
        name_ptr = STRINGS + index * 0x80
        write_string(machine, name_ptr, value)
        machine.cpu.mem_write(TABLE + index * 4, entry.to_bytes(4, "big"))
        machine.cpu.mem_write(entry, bytes(0x40))
        machine.cpu.mem_write(entry, name_ptr.to_bytes(4, "big"))
        payload = (0xF00D0000 + seed * 0x100 + index) & 0xFFFFFFFF
        machine.cpu.mem_write(entry + 4, payload.to_bytes(4, "big"))
        valid = int(index == match_index and match_valid)
        machine.cpu.mem_write(entry + 0x0C, valid.to_bytes(4, "big"))
        method_offset, callback_offset = FUNCTIONS[function][1:]
        if method_offset is not None:
            machine.cpu.mem_write(entry + 0x10, dispatch.to_bytes(4, "big"))
            signed_offset = (-8, 0, 0x20, 0x38)[(index + seed) % 4]
            machine.cpu.mem_write(dispatch + method_offset,
                                  (signed_offset & 0xFFFF).to_bytes(2, "big"))
            machine.cpu.mem_write(dispatch + callback_offset, CALLBACK.to_bytes(4, "big"))
    install_callback(machine)
    return argument


def main():
    elf = build_candidate()
    dol = Dol(ROOT / "baserom.dol")
    original = PowerPCMachine(dol, {name: (info[0], "gpr") for name, info in FUNCTIONS.items()})
    candidate = PowerPCMachine(dol, {name: (info[0], "gpr") for name, info in FUNCTIONS.items()},
                               elf=elf, use_original_symbols=False)
    cases = []
    scenarios = (
        ([], "target", -1, 0, 0),
        (["other"], "target", -1, 0, 1),
        (["target"], "target", 0, 0, 2),
        (["TARGET"], "target", 0, 1, 3),
        (["other", "TaRgEt", "tail"], "target", 1, 1, 4),
        (["first", "middle", "last"], "middle", 1, 0, 5),
        (["same", "same", "same"], "SAME", 0, 1, 6),
        (["alpha", "beta", "gamma", "delta"], "DELTA", 3, 1, 7),
    )
    for function in FUNCTIONS:
        for entries, key, match_index, match_valid, seed in scenarios:
            argument = (0xDA7A0001 ^ (seed * 0x01010101)) & 0xFFFFFFFF
            callback_result = (0xBEEF1234 ^ seed) & 0xFFFFFFFF
            params = []
            for machine in (original, candidate):
                prepare(machine, function, entries, key, match_index, match_valid,
                        callback_result, argument, seed)
                params.append((machine,))
            returns, recorders = [], []
            for (machine,) in params:
                if function == "func_8000A1FC":
                    returns.append(machine.call(function, LIST, KEY))
                else:
                    returns.append(machine.call(function, LIST, KEY, argument))
                recorders.append(bytes(machine.cpu.mem_read(RECORDER, 12)))
            expected_call = match_index >= 0 and match_valid
            expected_this = 0
            if expected_call:
                offset = (-8, 0, 0x20, 0x38)[(match_index + seed) % 4]
                expected_this = (ENTRY_BASE + match_index * 0x100 + offset) & 0xFFFFFFFF
            expected_record = (struct.pack(">III", expected_this if expected_call else 0,
                                           argument if expected_call else 0, callback_result)
                               if function != "func_8000A1FC" else
                               struct.pack(">III", 0, 0, callback_result))
            if function == "func_8000A1FC":
                expected_return = ((0xF00D0000 + seed * 0x100 + match_index) & 0xFFFFFFFF
                                   if expected_call else 0)
            else:
                expected_return = callback_result if expected_call else 0
            if returns != [expected_return, expected_return] or recorders != [expected_record, expected_record]:
                raise AssertionError({"function": function, "entries": entries, "key": key,
                                      "match_index": match_index, "match_valid": match_valid,
                                      "returns": returns, "recorders": [r.hex() for r in recorders],
                                      "expected_return": expected_return,
                                      "expected_recorder": expected_record.hex()})
            cases.append({"function": function, "entries": len(entries), "key": key,
                          "match_index": match_index, "match_valid": bool(match_valid),
                          "callback_invoked": bool(expected_call), "return": expected_return})

    files = ("baserom.dol", "research/object_list_search_candidates.cpp",
             "research/object_list_search.ld", "tools/verify_object_list_search.py",
             "tools/ppc_harness.py", "tools/dol.py")
    report = {
        "status": "passed", "dol_sha1": dol.sha1,
        "source_sha256": {path: sha256(ROOT / path) for path in files},
        "elf_path": "build/research/object_list_search.elf", "elf_sha256": sha256(elf),
        "per_function": {name: sum(c["function"] == name for c in cases) for name in FUNCTIONS},
        "per_function_addresses": {name: info[0] for name, info in FUNCTIONS.items()},
        "cases": cases,
        "scope": "All three original searches and C candidates matched eight scenarios each. The paired dispatchers cover case-insensitive matches, first-match handling, missing/inactive entries, callback offsets/arguments and return forwarding; the payload lookup checks active-only return and first-match behavior. The original DOL comparator is used, and only the per-entry callback is replaced by the same recorder in both dispatch runs.",
    }
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({"status": "passed", "functions": report["per_function"],
                      "total_comparisons": len(cases), "report": str(REPORT)}, indent=2))


if __name__ == "__main__":
    main()
