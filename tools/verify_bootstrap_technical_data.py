"""Differentially verify the technical-data table initializer against the DOL."""
import hashlib
import json
import os
from pathlib import Path
import struct
import subprocess

from dol import Dol
from ppc_harness import ROOT, PowerPCMachine, load_default_tools
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import UC_PPC_REG_3

TARGET = "APP_ParseTechnicalData__Fv"
TARGET_ADDRESS = 0x8000FE70
GAME_GLOBAL_POINTER = 0x801A5B44
TECHNICAL_DATA_POINTER = 0x801A5B20
ARENA_TABLE = 0x800F1010
GAME_GLOBAL = 0x81650000
GAME_GLOBAL_SIZE = 0x2E000
ARENA_DATA = 0x81688000
TECHNICAL_DATA = 0x81685000
PARSED_BASE = 0x81690000
PARSED_BASE_SIZE = 0x3000
REPORT = ROOT / "build/research/bootstrap-technical-data-verification.json"
FUNCTIONS = {TARGET: (TARGET_ADDRESS, None)}
DEPENDENCIES = {
    "func_8000FC94": 0x8000FC94,
    "func_80009ADC": 0x80009ADC,
    "func_80009B40": 0x80009B40,
    "func_80009B7C": 0x80009B7C,
    "func_80009C50": 0x80009C50,
    "func_80009CAC": 0x80009CAC,
    "func_80009D30": 0x80009D30,
}


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def compile_candidate():
    zig, linker = load_default_tools()
    out = ROOT / "build/research"
    out.mkdir(parents=True, exist_ok=True)
    source = ROOT / "research/bootstrap_candidates.cpp"
    obj = out / "bootstrap_candidates.o"
    elf = out / "bootstrap_candidates.elf"
    linker_script = out / "bootstrap_verification.ld"
    linker_script.write_text(
        "SECTIONS { . = 0x81400000; .text : { *(.text*) } "
        ".rodata : { *(.rodata*) } .data : { *(.data*) } "
        ".bss : { *(.bss*) *(COMMON) } }\n"
        + "\n".join(f"PROVIDE({name} = 0x{address:08X});"
                    for name, address in DEPENDENCIES.items())
        + "\n",
        encoding="utf-8")
    env = os.environ.copy()
    for key, dirname in (("ZIG_GLOBAL_CACHE_DIR", "bootstrap-zig-global-cache"),
                         ("ZIG_LOCAL_CACHE_DIR", "bootstrap-zig-local-cache")):
        cache = ROOT / "build" / dirname
        cache.mkdir(parents=True, exist_ok=True)
        env[key] = str(cache)
    compile_command = [
        str(zig), "c++", "-target", "powerpc-freestanding-none", "-O2",
        "-ffreestanding", "-fno-exceptions", "-fno-rtti", "-fno-stack-protector",
        "-ffp-contract=off", "-fno-vectorize", "-fno-slp-vectorize", "-fno-pic",
        "-nostdlib", "-I", str(ROOT), "-I", str(ROOT / "include"),
        "-c", str(source), "-o", str(obj),
    ]
    link_command = [str(linker), "-m", "elf32ppc", "-T", str(linker_script),
                    "--unresolved-symbols=ignore-all", str(obj), "-o", str(elf)]
    subprocess.run(compile_command, cwd=ROOT, env=env, check=True)
    subprocess.run(link_command, cwd=ROOT, check=True)
    zig_version = subprocess.run([str(zig), "version"], cwd=ROOT, check=True,
                                 capture_output=True, text=True).stdout.strip()
    linker_version = subprocess.run([str(linker), "--version"], cwd=ROOT, check=True,
                                    capture_output=True, text=True).stdout.splitlines()[0]
    return elf, compile_command, link_command, linker_script, zig_version, linker_version


def set_u32(machine, address, value):
    machine.cpu.mem_write(address, struct.pack(">I", value & 0xFFFFFFFF))


def get_u32(machine, address):
    return struct.unpack(">I", bytes(machine.cpu.mem_read(address, 4)))[0]


def make_dependency_stub(address, return_value=None):
    if return_value is None:
        words = (0x4E800020,)
    else:
        words = (0x3C608169, 0x60630000 | (return_value & 0xFFFF), 0x4E800020)
    return b"".join(struct.pack(">I", word) for word in words)


def install_dependencies(machine, call_trace, helper_addresses):
    for name, address in helper_addresses.items():
        result = PARSED_BASE if name == "func_8000FC94" else None
        machine.cpu.mem_write(address, make_dependency_stub(address, result))
        machine.cpu.ctl_flush_tb()

        def on_call(cpu, pc, size, user_data, helper=name, helper_address=address):
            if pc == helper_address:
                call_trace.append((helper, cpu.reg_read(UC_PPC_REG_3)))

        machine.cpu.hook_add(UC_HOOK_CODE, on_call)


def prepare_machine(machine, arena_index, table_seed):
    machine.cpu.mem_write(GAME_GLOBAL, bytes([0xA5]) * GAME_GLOBAL_SIZE)
    machine.cpu.mem_write(ARENA_DATA, bytes([0x5A]) * 0x1000)
    machine.cpu.mem_write(TECHNICAL_DATA, bytes(range(64)))
    machine.cpu.mem_write(PARSED_BASE, bytes([0xCC]) * PARSED_BASE_SIZE)
    set_u32(machine, GAME_GLOBAL_POINTER, GAME_GLOBAL)
    set_u32(machine, TECHNICAL_DATA_POINTER, TECHNICAL_DATA)
    set_u32(machine, GAME_GLOBAL + 0x518, ARENA_DATA)
    machine.cpu.mem_write(ARENA_DATA + 0x5BD, bytes((arena_index,)))

    table = b"".join(struct.pack(">I", (table_seed + i * 0x10203) & 0xFFFFFFFF)
                     for i in range(0x60))
    machine.cpu.mem_write(ARENA_TABLE, table)

def main():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(json.dumps({"status": "not_verified",
                                  "reason": "run in progress or failed"}, indent=2) + "\n",
                      encoding="utf-8")
    source = ROOT / "research/bootstrap_candidates.cpp"
    verifier = Path(__file__)
    dol_path = ROOT / "baserom.dol"
    (elf, compile_command, link_command, linker_script,
     zig_version, linker_version) = compile_candidate()
    dol = Dol(dol_path)
    original = PowerPCMachine(dol, FUNCTIONS)
    candidate = PowerPCMachine(dol, FUNCTIONS, elf=elf)
    original_trace, candidate_trace = [], []
    install_dependencies(original, original_trace, DEPENDENCIES)
    install_dependencies(candidate, candidate_trace, DEPENDENCIES)

    cases = []
    for arena_index, table_seed in ((0, 0x11000000), (2, 0x22000000),
                                    (5, 0x33000000)):
        # Reinitialize both machine memories independently for each run.
        original_trace.clear()
        candidate_trace.clear()
        prepare_machine(original, arena_index, table_seed)
        prepare_machine(candidate, arena_index, table_seed)
        original.call(TARGET, instruction_budget=100000)
        candidate.call(TARGET, instruction_budget=100000)

        original_game = bytes(original.cpu.mem_read(GAME_GLOBAL, GAME_GLOBAL_SIZE))
        candidate_game = bytes(candidate.cpu.mem_read(GAME_GLOBAL, GAME_GLOBAL_SIZE))
        original_base = bytes(original.cpu.mem_read(PARSED_BASE, PARSED_BASE_SIZE))
        candidate_base = bytes(candidate.cpu.mem_read(PARSED_BASE, PARSED_BASE_SIZE))
        if original_game != candidate_game:
            offsets = [i for i, (left, right) in enumerate(zip(original_game, candidate_game))
                       if left != right][:16]
            raise AssertionError(("game-global bytes differ", arena_index,
                                  [(hex(i), original_game[i], candidate_game[i])
                                   for i in offsets]))
        if original_base != candidate_base:
            offsets = [i for i, (left, right) in enumerate(zip(original_base, candidate_base))
                       if left != right][:16]
            raise AssertionError(("parsed block bytes differ", arena_index,
                                  [(hex(i), original_base[i], candidate_base[i])
                                   for i in offsets]))
        assert original_trace == candidate_trace, ("dependency call traces differ", arena_index)

        expected_calls = [("func_8000FC94", TECHNICAL_DATA),
                          ("func_80009ADC", PARSED_BASE)]
        expected_calls.extend(("func_80009B40", PARSED_BASE + 0x7D0 + i * 0x18)
                              for i in range(12))
        expected_calls.extend((
            ("func_80009B7C", PARSED_BASE + 0x8F0),
            ("func_80009C50", PARSED_BASE + 0xA20),
            ("func_80009CAC", PARSED_BASE + 0xC54),
            ("func_80009D30", PARSED_BASE + 0x28A0),
        ))
        assert original_trace == expected_calls, (original_trace, expected_calls)

        copied = []
        for player_index in range(4, 8):
            player_ptr = get_u32(original, GAME_GLOBAL + 0x4BC + player_index * 4)
            assert player_ptr == PARSED_BASE + 0x7D0 + player_index * 0x18
            record_index = arena_index * 12 + player_index * 3
            expected_record = [((table_seed + (record_index + n) * 0x10203) & 0xFFFFFFFF)
                               for n in range(3)]
            actual_record = [get_u32(original, player_ptr + n * 4) for n in range(3)]
            assert actual_record == expected_record, (arena_index, player_index,
                                                       actual_record, expected_record)
            copied.append({"player_index": player_index,
                           "record_words": [f"0x{x:08X}" for x in actual_record]})

        cases.append({"arena_index": arena_index,
                      "dependency_calls": len(original_trace),
                      "compared_game_global_bytes": GAME_GLOBAL_SIZE,
                      "compared_parsed_block_bytes": PARSED_BASE_SIZE,
                      "copied_arena_records": copied})

    report = {
        "status": "passed",
        "dol_sha1": dol.sha1,
        "source_sha256": {
            "baserom.dol": sha256(dol_path),
            "research/bootstrap_candidates.cpp": sha256(source),
            "tools/verify_bootstrap_technical_data.py": sha256(verifier),
            "build/research/bootstrap_verification.ld": sha256(linker_script),
        },
        "elf_path": "build/research/bootstrap_candidates.elf",
        "elf_sha256": sha256(elf),
        "object_path": "build/research/bootstrap_candidates.o",
        "object_sha256": sha256(ROOT / "build/research/bootstrap_candidates.o"),
        "per_function": {TARGET: len(cases)},
        "per_function_addresses": {TARGET: TARGET_ADDRESS},
        "cases": cases,
        "dependency_doubles": {
            name: {"address": f"0x{address:08X}",
                   "behavior": "returns deterministic parsed-block pointer" if name == "func_8000FC94"
                   else "records r3 and returns"}
            for name, address in DEPENDENCIES.items()
        },
        "compile_command": [str(x) for x in compile_command],
        "link_command": [str(x) for x in link_command],
        "tool_versions": {"zig": zig_version, "linker": linker_version},
        "scope": "APP_ParseTechnicalData orchestration, player pointer tables, arena-record copies, and initializer call order/arguments. The resource parser/allocation and record initializer internals are intercepted dependencies and are outside this routine's verification claim.",
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
