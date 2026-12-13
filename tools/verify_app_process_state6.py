"""Differentially verify APP_Process's state-6 pause/resume reset branch."""
import hashlib
import json
import os
from pathlib import Path
import struct
import subprocess

from dol import Dol
from ppc_harness import ROOT, PowerPCMachine, load_default_tools, STOP, STACK
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_LR, UC_PPC_REG_MSR, UC_PPC_REG_PC

NAME, ORIGINAL_ENTRY, STATE6_JOIN = "APP_ProcessState6Path__Fv", 0x8000D8D4, 0x8000F0E8
REPORT = ROOT / "build/research/app-process-state6-verification.json"
GAME_PTR, GAME = 0x801A5B44, 0x80100000
SPECIAL_VFUNC = 0x800F0000
SERVICES = {
    "func_80008BA0": (0x80008BA0, 1),
    "func_80009234": (0x80009234, 1),
    "InformNewGameFrame__13CEventManager": (0x8000371C, 1),
    "TIME_UpdateGameFrameCounter__Fv": (0x80029F08, 0),
    "fadeFromBlack__5CFade": (0x80009E54, 1),
    "TIME_ResetAll__Fv": (0x80029EE8, 0),
    "ResetClockAndQueues__13CEventManager": (0x800034E0, 1),
    "Reset__4Csfx": (0x80055F30, 1),
    "Reset__12CEnvironment": (0x8002FA08, 1),
    "Initialise__7CCamera": (0x8002A218, 1),
    "func_80048060": (0x80048060, 1),
    "func_80048D3C": (0x80048D3C, 1),
    "StartMusic__6CAudio": (0x8007B054, 1),
    "Reset__4COSD": (0x8005F4D8, 1),
}


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def build():
    zig, linker = load_default_tools()
    out = ROOT / "build/research"
    out.mkdir(parents=True, exist_ok=True)
    source = ROOT / "research/app_process_candidates.cpp"
    obj, elf, script = out / "app_process_candidates.o", out / "app_process_state6.elf", out / "app_process_state6.ld"
    script.write_text("SECTIONS { . = 0x81400000; .text : { *(.text*) } .rodata : { *(.rodata*) } .data : { *(.data*) } .bss : { *(.bss*) *(COMMON) } }\n" +
                      "\n".join(f"PROVIDE({name} = 0x{addr:08X});" for name, (addr, _) in SERVICES.items()) + "\n",
                      encoding="utf-8")
    env = os.environ.copy()
    for key, leaf in (("ZIG_GLOBAL_CACHE_DIR", "app-process-state6-zig-global-cache"),
                      ("ZIG_LOCAL_CACHE_DIR", "app-process-state6-zig-local-cache")):
        cache = ROOT / "build" / leaf
        cache.mkdir(parents=True, exist_ok=True)
        env[key] = str(cache)
    cc = [str(zig), "c++", "-target", "powerpc-freestanding-none", "-O2", "-ffreestanding",
          "-fno-exceptions", "-fno-rtti", "-fno-stack-protector", "-ffp-contract=off",
          "-fno-vectorize", "-fno-slp-vectorize", "-fno-pic", "-nostdlib", "-I", str(ROOT),
          "-I", str(ROOT / "include"), "-c", str(source), "-o", str(obj)]
    ld = [str(linker), "-m", "elf32ppc", "-T", str(script), "--unresolved-symbols=ignore-all", str(obj), "-o", str(elf)]
    subprocess.run(cc, cwd=ROOT, env=env, check=True)
    subprocess.run(ld, cwd=ROOT, check=True)
    versions = {"zig": subprocess.run([str(zig), "version"], capture_output=True, text=True, check=True).stdout.strip(),
                "linker": subprocess.run([str(linker), "--version"], capture_output=True, text=True, check=True).stdout.splitlines()[0]}
    return source, obj, elf, script, cc, ld, versions


def initial_memory(mode, player_count, match_flag, has_special_event):
    match = 0x80140000
    pointers = {
        0x2D890: 0x80141000, 0x2D884: 0x80142000, 0x2D888: 0x80143000,
        0x2D87C: 0x80144000, 0x2D880: 0x80145000 if has_special_event else 0,
        0x2D878: 0x80146000, 0x2D894: 0x80147000, 0x2D88C: 0x80148000,
    }
    data = {
        GAME_PTR: struct.pack(">I", GAME),
        0x800FC1F0: struct.pack(">I", 0x80149000),
        0x800FC218: struct.pack(">I", 0x8014A000),
        GAME + 0x500: struct.pack(">I", 0x00000100),  # suppress frame-counter update
        GAME + 0x518: struct.pack(">I", match),
        GAME + 0x2D874: bytes([3]),
        GAME + 0x2D875: bytes([player_count]),
        GAME + 0x2D884: struct.pack(">I", 0x80142000),
        0x80194BB8: bytes((6, 6)),
        match + 0x5BD: bytes([mode]),
        match + 0x5CC: struct.pack(">I", match_flag),
    }
    for offset, pointer in pointers.items():
        data[GAME + offset] = struct.pack(">I", pointer)
    if has_special_event:
        data[0x80145000] = struct.pack(">I", 0x8014B000)
        data[0x8014B018] = struct.pack(">h", 4)
        data[0x8014B01C] = struct.pack(">I", SPECIAL_VFUNC)
    return data


def execute(machine, initial, original):
    cpu = machine.cpu
    for i in range(32):
        cpu.reg_write(UC_PPC_REG_0 + i, 0)
    cpu.reg_write(UC_PPC_REG_1, STACK)
    cpu.reg_write(UC_PPC_REG_LR, STOP)
    cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
    for address, value in initial.items():
        cpu.mem_write(address, value)
    trace = []
    for service, (address, argc) in SERVICES.items():
        cpu.mem_write(address, struct.pack(">I", 0x4E800020))
        def service_hook(uc, pc, size, user, label=service, target=address, n=argc):
            if pc == target:
                trace.append((label, tuple(uc.reg_read(UC_PPC_REG_3 + i) for i in range(n))))
        cpu.hook_add(UC_HOOK_CODE, service_hook)
    cpu.mem_write(SPECIAL_VFUNC, struct.pack(">I", 0x4E800020))
    def vfunc_hook(uc, pc, size, user):
        if pc == SPECIAL_VFUNC:
            trace.append(("special_event_vfunc", (uc.reg_read(UC_PPC_REG_3),)))
    cpu.hook_add(UC_HOOK_CODE, vfunc_hook)
    if original:
        def stop_at_state7(uc, pc, size, user):
            if pc == STATE6_JOIN:
                uc.emu_stop()
        cpu.hook_add(UC_HOOK_CODE, stop_at_state7)
        start = ORIGINAL_ENTRY
    else:
        start = machine.symbols[NAME]
    cpu.ctl_flush_tb()
    cpu.emu_start(start, STOP, count=100000)
    expected_pc = STATE6_JOIN if original else STOP
    if cpu.reg_read(UC_PPC_REG_PC) != expected_pc:
        raise AssertionError(f"stopped at {cpu.reg_read(UC_PPC_REG_PC):#x}; expected {expected_pc:#x}")
    if original and cpu.reg_read(UC_PPC_REG_1) != STACK - 0x108:
        raise AssertionError("original APP_Process frame is not active at the state-7 join")
    if not original and cpu.reg_read(UC_PPC_REG_1) != STACK:
        raise AssertionError("candidate did not restore the stack")
    return trace


def main():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text('{"status":"not_verified","reason":"run in progress or failed"}\n', encoding="utf-8")
    source, obj, elf, script, cc, ld, versions = build()
    dol_path = ROOT / "baserom.dol"
    dol = Dol(dol_path)
    cases = []
    for mode in (0, 1, 2, 3, 4, 5, 6, 7, 255):
        for player_count in (0, 1, 2, 3, 4):
            for match_flag in (0, 1):
                for has_special_event in (False, True):
                    initial = initial_memory(mode, player_count, match_flag, has_special_event)
                    original = PowerPCMachine(dol, {NAME: (ORIGINAL_ENTRY, None)})
                    candidate = PowerPCMachine(dol, {NAME: (ORIGINAL_ENTRY, None)}, elf=elf)
                    expected = execute(original, initial, True)
                    actual = execute(candidate, initial, False)
                    game_bytes = 0x2D900
                    original_game = bytes(original.cpu.mem_read(GAME, game_bytes))
                    candidate_game = bytes(candidate.cpu.mem_read(GAME, game_bytes))
                    original_state = bytes(original.cpu.mem_read(0x80194BB8, 4))
                    candidate_state = bytes(candidate.cpu.mem_read(0x80194BB8, 4))
                    if expected != actual:
                        raise AssertionError(f"trace mismatch for {mode}/{player_count}/{match_flag}/{has_special_event}: {expected!r} != {actual!r}")
                    if original_game != candidate_game or original_state != candidate_state:
                        for i, (a, b) in enumerate(zip(original_game, candidate_game)):
                            if a != b:
                                raise AssertionError(f"game global mismatch at +0x{i:x} for fixture {mode}/{player_count}/{match_flag}/{has_special_event}: {a:#x} != {b:#x}")
                        raise AssertionError("application state bytes differ")
                    cases.append({"mode": mode, "player_count": player_count, "match_flag": match_flag,
                                  "special_event_present": has_special_event,
                                  "service_trace": [[name, [f"0x{x:08X}" for x in args]] for name, args in expected],
                                  "state_bytes_after": list(original_state),
                                  "game_global_bytes_compared": game_bytes})
    report = {
        "status": "passed", "dol_sha1": dol.sha1,
        "source_sha256": {"baserom.dol": sha(dol_path), "research/app_process_candidates.cpp": sha(source),
                          "tools/verify_app_process_state6.py": sha(Path(__file__)),
                          "build/research/app_process_state6.ld": sha(script)},
        "elf_path": "build/research/app_process_state6.elf", "elf_sha256": sha(elf),
        "object_path": "build/research/app_process_candidates.o", "object_sha256": sha(obj),
        "per_function": {NAME: len(cases)}, "per_function_addresses": {NAME: ORIGINAL_ENTRY},
        "cases": cases, "compile_command": cc, "link_command": ld, "tool_versions": versions,
        "dependency_doubles": {name: {"address": f"0x{address:08X}", "behavior": "records the declared arguments and returns"}
                               for name, (address, _) in SERVICES.items()} | {"special_event_vfunc": {"address": f"0x{SPECIAL_VFUNC:08X}", "behavior": "records adjusted this pointer and returns"}},
        "scope": "APP_Process state-6 branch through its state-7 join: exact ordered direct/virtual service traces, all game-global bytes through +0x2D8FF, application state bytes, and original/candidate stack boundary. Callee internals are return-only dependencies and are outside this branch orchestration claim; other APP_Process states remain assembly.",
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": report["status"], "cases": len(cases), "report": str(REPORT),
                      "elf_sha256": report["elf_sha256"], "object_sha256": report["object_sha256"]}, indent=2))


if __name__ == "__main__":
    main()
