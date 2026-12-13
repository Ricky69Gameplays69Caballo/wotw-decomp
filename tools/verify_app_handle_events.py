"""Differentially verify APP_HandleEvents against the pristine GTJE5L DOL."""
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

TARGET = "APP_HandleEvents__FUiUiUi"
TARGET_ADDRESS = 0x8000C6FC
REPORT = ROOT / "build/research/app-handle-events-verification.json"
GAME = 0x81500000
GAME_SIZE = 0x2E000
MATCH = 0x81540000
MATCH_SIZE = 0x700
FADE = 0x81630000
AUDIO = 0x81631000
EVENTS = 0x81632000
OSD = 0x81633000
SCENE = 0x81640000
VTABLE = 0x81641000
SCENE_METHOD = SCENE + 0x2000
GLOBALS = 0x80194BA0
GLOBALS_SIZE = 0x40
LIMIT = 0x801A5C00
LIMIT_SIZE = 0x20

FUNCTIONS = {TARGET: (TARGET_ADDRESS, None)}
DEPENDENCIES = {
    "SHK_Pause__Fv": 0x80046B74,
    "SHK_Unpause__Fv": 0x80046C2C,
    "Pause__6CAudio": 0x8007ABD0,
    "Unpause__6CAudio": 0x8007AC10,
    "fadeToBlack__5CFade": 0x80009E30,
    "fadeFromBlack__5CFade": 0x80009E54,
    "PostEvent__13CEventManagerUiUiUi": 0x80003604,
    "StopMusic__6CAudio": 0x8007B080,
    "StartSting__6CAudioUc": 0x8007ADA8,
    "SAVE_UpdateProgression__FUc": 0x800297DC,
    "StopBouncingText__4COSDb": 0x8005FC78,
    "StopEvent__6CAudioPv": 0x8007B9D4,
    "StopAudioDueToAnimation__11CPlayerAnim": 0x8003C1A8,
}
DEPENDENCY_ARG_COUNTS = {
    "SHK_Pause__Fv": 0, "SHK_Unpause__Fv": 0,
    "Pause__6CAudio": 1, "Unpause__6CAudio": 1,
    "fadeToBlack__5CFade": 1, "fadeFromBlack__5CFade": 1,
    "PostEvent__13CEventManagerUiUiUi": 4,
    "StopMusic__6CAudio": 1, "StartSting__6CAudioUc": 2,
    "SAVE_UpdateProgression__FUc": 1, "StopBouncingText__4COSDb": 2,
    "StopEvent__6CAudioPv": 2, "StopAudioDueToAnimation__11CPlayerAnim": 1,
}


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def compile_candidate():
    zig, linker = load_default_tools()
    out = ROOT / "build/research"
    out.mkdir(parents=True, exist_ok=True)
    source = ROOT / "research/app_event_candidates.cpp"
    obj = out / "app_event_candidates.o"
    elf = out / "app_event_candidates.elf"
    script = out / "app_event_verification.ld"
    script.write_text(
        "SECTIONS { . = 0x81400000; .text : { *(.text*) } .rodata : { *(.rodata*) } "
        ".data : { *(.data*) } .bss : { *(.bss*) *(COMMON) } }\n" +
        "\n".join(f"PROVIDE({name} = 0x{address:08X});"
                  for name, address in DEPENDENCIES.items()) + "\n",
        encoding="utf-8")
    env = os.environ.copy()
    for key, suffix in (("ZIG_GLOBAL_CACHE_DIR", "app-event-zig-global-cache"),
                        ("ZIG_LOCAL_CACHE_DIR", "app-event-zig-local-cache")):
        cache = ROOT / "build" / suffix
        cache.mkdir(parents=True, exist_ok=True)
        env[key] = str(cache)
    compile_cmd = [str(zig), "c++", "-target", "powerpc-freestanding-none", "-O2",
                   "-ffreestanding", "-fno-exceptions", "-fno-rtti", "-fno-stack-protector",
                   "-ffp-contract=off", "-fno-vectorize", "-fno-slp-vectorize", "-fno-pic",
                   "-nostdlib", "-I", str(ROOT), "-I", str(ROOT / "include"),
                   "-c", str(source), "-o", str(obj)]
    link_cmd = [str(linker), "-m", "elf32ppc", "-T", str(script),
                "--unresolved-symbols=ignore-all", str(obj), "-o", str(elf)]
    subprocess.run(compile_cmd, cwd=ROOT, env=env, check=True)
    subprocess.run(link_cmd, cwd=ROOT, check=True)
    versions = {
        "zig": subprocess.run([str(zig), "version"], check=True, capture_output=True,
                               text=True).stdout.strip(),
        "linker": subprocess.run([str(linker), "--version"], check=True, capture_output=True,
                                  text=True).stdout.splitlines()[0],
    }
    return elf, script, compile_cmd, link_cmd, versions


def w8(cpu, addr, val):
    cpu.mem_write(addr, bytes((val & 0xFF,)))


def w16(cpu, addr, val):
    cpu.mem_write(addr, struct.pack(">h", val))


def w32(cpu, addr, val):
    cpu.mem_write(addr, struct.pack(">I", val & 0xFFFFFFFF))


def stub_dependencies(machine, trace):
    for name, address in DEPENDENCIES.items():
        machine.cpu.mem_write(address, struct.pack(">I", 0x4E800020))  # blr
        def on_call(cpu, pc, size, user, symbol=name, target=address):
            if pc == target:
                trace.append((symbol, tuple(cpu.reg_read(UC_PPC_REG_3 + i)
                                            for i in range(DEPENDENCY_ARG_COUNTS[symbol]))))
        machine.cpu.hook_add(UC_HOOK_CODE, on_call)
    machine.cpu.mem_write(SCENE_METHOD, struct.pack(">I", 0x4E800020))
    def scene_call(cpu, pc, size, user):
        if pc == SCENE_METHOD:
            trace.append(("scene_virtual_method", (cpu.reg_read(UC_PPC_REG_3),)))
    machine.cpu.hook_add(UC_HOOK_CODE, scene_call)
    machine.cpu.ctl_flush_tb()


CASES = [
    {"name": "reset-empty", "args": (0x100, 0, 0), "players": 0},
    {"name": "reset-four-no-match", "args": (0x100, 0, 0), "players": 4},
    {"name": "reset-existing-match-phase0", "args": (0x100, 0, 0), "players": 3,
     "match5d0": 1},
    {"name": "reset-existing-match-phase1", "args": (0x100, 0, 0), "players": 3,
     "match5d0": 1, "game_d8a0": 1},
    {"name": "transition-start", "args": (0x101, 0, 0), "state2": 1,
     "match5be": 0, "match5bf": 1, "global_b0": 0, "scene": True},
    {"name": "transition-start-alternate-sting", "args": (0x101, 0, 0), "state2": 1,
     "match5be": 1, "match5bf": 1, "global_b0": 0},
    {"name": "transition-restart", "args": (0x101, 0, 0), "state2": 2,
     "global_b4": 1},
    {"name": "transition-state6", "args": (0x101, 0, 0), "state2": 2},
    {"name": "transition-state8-preserve", "args": (0x101, 0, 0), "state2": 2,
     "game2b4": 1, "match5be": 0, "match5c4": 0, "game2bc": 0},
    {"name": "transition-state8-clear", "args": (0x101, 0, 0), "state2": 2,
     "game_d8a8": 1, "match5be": 1},
    {"name": "transition-type3", "args": (0x101, 0, 0), "state2": 3},
    {"name": "transition-type4", "args": (0x101, 0, 0), "state2": 4},
    {"name": "fade-reset-match", "args": (0x102, 1, 0)},
    {"name": "fade-preserve-match", "args": (0x102, 0, 1)},
    {"name": "clear-match-state", "args": (0x103, 0, 0)},
    {"name": "pause", "args": (0x107, 0, 0)},
    {"name": "unpause", "args": (0x108, 0, 0)},
    {"name": "match-end-duplicate", "args": (0x400, 0, 1), "game2b0": 1},
    {"name": "match-end-nonzero-winner", "args": (0x400, 2, 1)},
    {"name": "match-end-tiebreak-wins", "args": (0x400, 0, 0), "players": 2,
     "match5d0": 1, "match5be": 1, "limit": 2},
    {"name": "match-end-limit-winner0", "args": (0x400, 0, 0), "players": 2,
     "limit": 1},
    {"name": "match-end-half-limit-winner1", "args": (0x400, 0, 1), "players": 2,
     "limit": 4, "player_lives": [0, 1]},
    {"name": "match-end-no-limit", "args": (0x400, 0, 1), "players": 2,
     "limit": 8, "player_lives": [0, 1]},
    {"name": "all-players-finished-no", "args": (0x401, 0, 0), "players": 2},
    {"name": "all-players-finished-yes", "args": (0x401, 1, 0), "players": 2},
    {"name": "results-final-player-and-events", "args": (0x402, 0, 0), "players": 4,
     "player_audio_events": [0, 2, 3]},
    {"name": "results-duplicate", "args": (0x402, 1, 0), "state2": 2},
]


def prepare(machine, case):
    cpu = machine.cpu
    cpu.mem_write(GAME, bytes([0xA5]) * GAME_SIZE)
    cpu.mem_write(MATCH, bytes([0x5A]) * MATCH_SIZE)
    cpu.mem_write(FADE, bytes([0x11]) * 0x100)
    cpu.mem_write(AUDIO, bytes([0x22]) * 0x100)
    cpu.mem_write(EVENTS, bytes([0x33]) * 0x100)
    cpu.mem_write(OSD, bytes([0x44]) * 0x100)
    cpu.mem_write(GLOBALS, bytes([0x66]) * GLOBALS_SIZE)
    cpu.mem_write(LIMIT, bytes([0x77]) * LIMIT_SIZE)
    w32(cpu, 0x801A5B44, GAME)
    w32(cpu, GAME + 0x518, MATCH)
    w32(cpu, GAME + 0x2D884, EVENTS)
    w32(cpu, GAME + 0x2D890, FADE)
    w32(cpu, GAME + 0x2D894, AUDIO)
    w32(cpu, GAME + 0x2D88C, OSD)
    w32(cpu, GAME + 0x2D880, SCENE if case.get("scene") else 0)
    w8(cpu, GAME + 0x2D875, case.get("players", 2))
    w32(cpu, MATCH + 0x5D0, case.get("match5d0", 0))
    w8(cpu, MATCH + 0x5BE, case.get("match5be", 0))
    w8(cpu, MATCH + 0x5BF, case.get("match5bf", 0))
    w32(cpu, MATCH + 0x5C4, case.get("match5c4", 1))
    w8(cpu, MATCH + 0x56B, 3)
    w32(cpu, GAME + 0x2D8A0, case.get("game_d8a0", 0))
    w32(cpu, GAME + 0x2D8A8, case.get("game_d8a8", 0))
    w32(cpu, GAME + 0x2B0, case.get("game2b0", 0))
    w32(cpu, GAME + 0x2B4, case.get("game2b4", 0))
    w32(cpu, GAME + 0x2BC, case.get("game2bc", 1))
    w8(cpu, 0x80194BBA, case.get("state2", 0))
    w32(cpu, 0x80194BB4, case.get("global_b4", 0))
    w8(cpu, 0x801A5C14, case.get("limit", 5))
    for i, lives in enumerate(case.get("player_lives", [])):
        w8(cpu, GAME + 0x2C4 + i, lives)
    for i in case.get("player_audio_events", []):
        player = GAME + i * 0xB400 + 0xE5C
        w32(cpu, player + 0x7E24, 0x12340000 + i)
    if case.get("scene"):
        cpu.mem_write(VTABLE, bytes(0x80))
        w32(cpu, SCENE, VTABLE)
        w16(cpu, VTABLE + 0x48, SCENE_METHOD - SCENE)
        w32(cpu, VTABLE + 0x4C, 0x81642000)
        cpu.mem_write(SCENE_METHOD, struct.pack(">I", 0x4E800020))


def snapshot(machine):
    cpu = machine.cpu
    return {
        "game": bytes(cpu.mem_read(GAME, GAME_SIZE)),
        "match": bytes(cpu.mem_read(MATCH, MATCH_SIZE)),
        "fade": bytes(cpu.mem_read(FADE, 0x100)),
        "globals": bytes(cpu.mem_read(GLOBALS, GLOBALS_SIZE)),
        "limit": bytes(cpu.mem_read(LIMIT, LIMIT_SIZE)),
    }


def main():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(json.dumps({"status": "not_verified", "reason": "run in progress or failed"},
                                 indent=2) + "\n", encoding="utf-8")
    source = ROOT / "research/app_event_candidates.cpp"
    verifier = Path(__file__)
    dol_path = ROOT / "baserom.dol"
    elf, linker_script, compile_cmd, link_cmd, versions = compile_candidate()
    dol = Dol(dol_path)
    original = PowerPCMachine(dol, FUNCTIONS)
    candidate = PowerPCMachine(dol, FUNCTIONS, elf=elf)
    original_trace, candidate_trace = [], []
    stub_dependencies(original, original_trace)
    stub_dependencies(candidate, candidate_trace)

    results = []
    for case in CASES:
        original_trace.clear()
        candidate_trace.clear()
        prepare(original, case)
        prepare(candidate, case)
        original.call(TARGET, *case["args"], instruction_budget=150000)
        candidate.call(TARGET, *case["args"], instruction_budget=150000)
        a, b = snapshot(original), snapshot(candidate)
        if a != b:
            differing = {}
            for region in a:
                if a[region] != b[region]:
                    differing[region] = [i for i, (x, y) in enumerate(zip(a[region], b[region]))
                                         if x != y][:12]
            raise AssertionError(f"{case['name']}: state mismatch {differing}; "
                                 f"traces {original_trace!r} != {candidate_trace!r}")
        if original_trace != candidate_trace:
            raise AssertionError(f"{case['name']}: call trace mismatch: "
                                 f"{original_trace!r} != {candidate_trace!r}")
        results.append({"name": case["name"], "event": f"0x{case['args'][0]:03X}",
                        "calls": len(original_trace),
                        "compared_bytes": sum(len(v) for v in a.values()),
                        "dependency_trace": [[name, [f"0x{x:08X}" for x in args]]
                                             for name, args in original_trace]})

    report = {
        "status": "passed", "dol_sha1": dol.sha1, "case_count": len(results),
        "source_sha256": {
            "baserom.dol": sha256(dol_path),
            "research/app_event_candidates.cpp": sha256(source),
            "tools/verify_app_handle_events.py": sha256(verifier),
            "build/research/app_event_verification.ld": sha256(linker_script),
        },
        "elf_path": "build/research/app_event_candidates.elf", "elf_sha256": sha256(elf),
        "object_path": "build/research/app_event_candidates.o",
        "object_sha256": sha256(ROOT / "build/research/app_event_candidates.o"),
        "function_address": f"0x{TARGET_ADDRESS:08X}",
        "per_function": {TARGET: len(results)}, "per_function_addresses": {TARGET: TARGET_ADDRESS},
        "cases": results,
        "dependency_doubles": {name: {"address": f"0x{addr:08X}",
                                       "behavior": f"records {DEPENDENCY_ARG_COUNTS[name]} ABI argument(s) and returns"}
                               for name, addr in DEPENDENCIES.items()} |
                              {"scene virtual method": {"address": f"0x{SCENE_METHOD:08X}",
                                                        "behavior": "fixture blr; records receiver"}},
        "compile_command": compile_cmd, "link_command": link_cmd, "tool_versions": versions,
        "scope": "APP_HandleEvents control flow, persistent game/global/fade state, and calls to intercepted audio, event, save, shake, and fade dependencies. Dependency internals are outside scope; event paths listed in cases are covered.",
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
