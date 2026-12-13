"""Differentially verify APP_Process's state-7 gameplay/pause orchestration."""
import hashlib
import itertools
import json
import os
from pathlib import Path
import struct
import subprocess

from dol import Dol
from ppc_harness import ROOT, PowerPCMachine, load_default_tools, STOP, STACK
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_LR, UC_PPC_REG_MSR, UC_PPC_REG_PC

NAME, ORIGINAL_ENTRY, STATE7_JOIN = "APP_ProcessState7Path__Fv", 0x8000D8D4, 0x8000F0E8
REPORT = ROOT / "build/research/app-process-state7-verification.json"
GAME_PTR, GAME, SPECIAL_VFUNC = 0x801A5B44, 0x80100000, 0x800F0000
SERVICES = {
    "func_80008BA0": (0x80008BA0, 1), "func_80009234": (0x80009234, 1),
    "InformNewGameFrame__13CEventManager": (0x8000371C, 1),
    "TIME_UpdateGameFrameCounter__Fv": (0x80029F08, 0),
    "func_80006450": (0x80006450, 1), "func_800091B8": (0x800091B8, 1),
    "Pause__6CAudio": (0x8007ABD0, 1), "SHK_Pause__Fv": (0x80046B74, 0),
    "Unpause__6CAudio": (0x8007AC10, 1), "SHK_Unpause__Fv": (0x80046C2C, 0),
    "func_8006255C": (0x8006255C, 1), "func_80060864": (0x80060864, 1),
    "func_8000D748": (0x8000D748, 0), "func_80007634": (0x80007634, 1),
    "func_8002FC74": (0x8002FC74, 1), "func_80048BF0": (0x80048BF0, 1),
    "func_8000D814": (0x8000D814, 1), "func_800474FC": (0x800474FC, 1),
    "UpdateEffects__4Csfx": (0x800556EC, 1), "func_8002BFE8": (0x8002BFE8, 1),
    "func_8007B378": (0x8007B378, 1),
}


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def build():
    zig, linker = load_default_tools()
    out = ROOT / "build/research"
    out.mkdir(parents=True, exist_ok=True)
    source = ROOT / "research/app_process_candidates.cpp"
    obj, elf, script = out / "app_process_candidates.o", out / "app_process_state7.elf", out / "app_process_state7.ld"
    script.write_text("SECTIONS { . = 0x81400000; .text : { *(.text*) } .rodata : { *(.rodata*) } .data : { *(.data*) } .bss : { *(.bss*) *(COMMON) } }\n" +
                      "\n".join(f"PROVIDE({name} = 0x{addr:08X});" for name, (addr, _) in SERVICES.items()) + "\n",
                      encoding="utf-8")
    env = os.environ.copy()
    for key, leaf in (("ZIG_GLOBAL_CACHE_DIR", "app-process-state7-zig-global-cache"),
                      ("ZIG_LOCAL_CACHE_DIR", "app-process-state7-zig-local-cache")):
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


class Runner:
    def __init__(self, machine, original):
        self.machine, self.original, self.trace = machine, original, []
        self.cpu = machine.cpu
        for service, (address, argc) in SERVICES.items():
            def hook(uc, pc, size, user, label=service, target=address, count=argc, runner=self):
                if pc == target:
                    runner.trace.append((label, tuple(uc.reg_read(UC_PPC_REG_3 + i) for i in range(count))))
            self.cpu.hook_add(UC_HOOK_CODE, hook)
        self.cpu.hook_add(UC_HOOK_CODE, self.stop_hook)
        self.cpu.hook_add(UC_HOOK_CODE, self.virtual_hook)

    def stop_hook(self, uc, pc, size, user):
        if self.original and pc == STATE7_JOIN:
            uc.emu_stop()

    def virtual_hook(self, uc, pc, size, user):
        if pc == SPECIAL_VFUNC:
            self.trace.append(("special_event_vfunc", (uc.reg_read(UC_PPC_REG_3),)))

    def run(self, initial, allocation_result):
        cpu = self.cpu
        self.trace.clear()
        for i in range(32):
            cpu.reg_write(UC_PPC_REG_0 + i, 0)
        cpu.reg_write(UC_PPC_REG_1, STACK)
        cpu.reg_write(UC_PPC_REG_LR, STOP)
        cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
        for address, value in initial.items():
            cpu.mem_write(address, value)
        for address, _ in SERVICES.values():
            cpu.mem_write(address, struct.pack(">I", 0x4E800020))
        alloc_address = SERVICES["func_8000D814"][0]
        cpu.mem_write(alloc_address, struct.pack(">II", 0x38600000 | int(allocation_result), 0x4E800020))
        cpu.mem_write(SPECIAL_VFUNC, struct.pack(">I", 0x4E800020))
        cpu.ctl_flush_tb()
        start = ORIGINAL_ENTRY if self.original else self.machine.symbols[NAME]
        cpu.emu_start(start, STOP, count=100000)
        expected = STATE7_JOIN if self.original else STOP
        if cpu.reg_read(UC_PPC_REG_PC) != expected:
            raise AssertionError(f"stopped at {cpu.reg_read(UC_PPC_REG_PC):#x}; expected {expected:#x}")
        expected_sp = STACK - 0x108 if self.original else STACK
        if cpu.reg_read(UC_PPC_REG_1) != expected_sp:
            raise AssertionError(f"stack boundary mismatch: {cpu.reg_read(UC_PPC_REG_1):#x} != {expected_sp:#x}")
        return list(self.trace)


def make_fixture(pause_mask, pause_latch, transition, menu_flag, transition_ready,
                 event_gate, special_disabled, player_count, special_present,
                 allocator_result, active_pattern):
    match = 0x80140000
    pointer_values = {
        0x2D894: 0x80141000, 0x2D88C: 0x80142000, 0x2D87C: 0x80143000,
        0x2D880: 0x80144000 if special_present else 0, 0x2D888: 0x80145000,
        0x2D878: 0x80146000, 0x4FC: 0x80147000, 0x510: 0x80148000,
        0x2D884: 0x80149000,
    }
    data = {
        GAME_PTR: struct.pack(">I", GAME), 0x800FC1F0: struct.pack(">I", 0x8014A000),
        0x800FC218: struct.pack(">I", 0x8014B000), GAME + 0x500: struct.pack(">I", pause_mask),
        GAME + 0x518: struct.pack(">I", match), GAME + 0x2D874: bytes([player_count]),
        GAME + 0x2D875: bytes([player_count]), GAME + 0x2D8AC: struct.pack(">I", transition),
        GAME + 0x2D8A8: struct.pack(">I", menu_flag), GAME + 0x2D8B0: struct.pack(">I", transition_ready),
        GAME + 0x2D8A4: struct.pack(">I", event_gate), GAME + 0x2D8C0: struct.pack(">I", special_disabled),
        0x800FCC90: struct.pack(">I", pause_latch), 0x80194BB8: bytes((7, 7)),
    }
    for offset, pointer in pointer_values.items():
        data[GAME + offset] = struct.pack(">I", pointer)
    if special_present:
        data[0x80144000] = struct.pack(">I", 0x8014C000)
        data[0x8014C028] = struct.pack(">h", 4)
        data[0x8014C02C] = struct.pack(">I", SPECIAL_VFUNC)
    for i in range(player_count):
        data[GAME + i * 0xB400 + 0xB90C] = bytes([1 if active_pattern else 0])
    return data


def main():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text('{"status":"not_verified","reason":"run in progress or failed"}\n', encoding="utf-8")
    source, obj, elf, script, cc, ld, versions = build()
    dol_path = ROOT / "baserom.dol"
    dol = Dol(dol_path)
    original_machine = PowerPCMachine(dol, {NAME: (ORIGINAL_ENTRY, None)})
    candidate_machine = PowerPCMachine(dol, {NAME: (ORIGINAL_ENTRY, None)}, elf=elf)
    original, candidate = Runner(original_machine, True), Runner(candidate_machine, False)
    cases = []
    flag_cases = list(itertools.product((0, 1), repeat=4))
    case_id = 0
    for (pause_mask, pause_latch, flags, player_count, special_present,
         special_disabled, allocation_result, active_pattern) in itertools.product(
             (0, 0x100), (0, 1), flag_cases, (0, 3), (False, True), (0, 1), (0, 1), (False, True)):
        transition, menu_flag, transition_ready, event_gate = flags
        initial = make_fixture(pause_mask, pause_latch, transition, menu_flag,
                               transition_ready, event_gate, special_disabled,
                               player_count, special_present, allocation_result, active_pattern)
        expected = original.run(initial, allocation_result)
        actual = candidate.run(initial, allocation_result)
        if expected != actual:
            raise AssertionError(f"trace mismatch case {case_id}: {expected!r} != {actual!r}")
        original_game = bytes(original.cpu.mem_read(GAME, 0x2D900))
        candidate_game = bytes(candidate.cpu.mem_read(GAME, 0x2D900))
        original_globals = bytes(original.cpu.mem_read(0x800FCC90, 4))
        candidate_globals = bytes(candidate.cpu.mem_read(0x800FCC90, 4))
        original_state = bytes(original.cpu.mem_read(0x80194BB8, 4))
        candidate_state = bytes(candidate.cpu.mem_read(0x80194BB8, 4))
        if original_game != candidate_game or original_globals != candidate_globals or original_state != candidate_state:
            mismatch = next((i for i, (a, b) in enumerate(zip(original_game, candidate_game)) if a != b), None)
            raise AssertionError(f"memory mismatch case {case_id}, game offset {mismatch!r}, globals {original_globals!r}/{candidate_globals!r}, state {original_state!r}/{candidate_state!r}")
        cases.append({"pause_mask": pause_mask, "pause_latch": pause_latch,
                      "transition": transition, "menu_flag": menu_flag,
                      "transition_ready": transition_ready, "event_gate": event_gate,
                      "special_disabled": special_disabled, "player_count": player_count,
                      "special_present": special_present, "allocator_result": allocation_result,
                      "active_pattern": active_pattern,
                      "trace": [[name, [f"0x{x:08X}" for x in args]] for name, args in expected]})
        case_id += 1
    report = {
        "status": "passed", "dol_sha1": dol.sha1,
        "source_sha256": {"baserom.dol": sha(dol_path), "research/app_process_candidates.cpp": sha(source),
                          "tools/verify_app_process_state7.py": sha(Path(__file__)),
                          "build/research/app_process_state7.ld": sha(script)},
        "elf_path": "build/research/app_process_state7.elf", "elf_sha256": sha(elf),
        "object_path": "build/research/app_process_candidates.o", "object_sha256": sha(obj),
        "per_function": {NAME: len(cases)}, "per_function_addresses": {NAME: ORIGINAL_ENTRY},
        "cases": cases, "compile_command": cc, "link_command": ld, "tool_versions": versions,
        "dependency_doubles": {name: {"address": f"0x{address:08X}", "behavior": "records arguments and returns; func_8000D814 has fixture-controlled r3"}
                               for name, (address, _) in SERVICES.items()} | {"special_event_vfunc": {"address": f"0x{SPECIAL_VFUNC:08X}", "behavior": "records adjusted this pointer and returns"}},
        "scope": "APP_Process state-7 gameplay/pause orchestration through the common-tail join: ordered direct and virtual service traces, arguments, all 0x2D900 game-global bytes, pause latch, four application-state bytes and stack boundary. Dependencies are return-only trace hooks (allocator return fixture-controlled); their internals are outside this claim. Other APP_Process states remain assembly.",
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": report["status"], "cases": len(cases), "report": str(REPORT),
                      "elf_sha256": report["elf_sha256"], "object_sha256": report["object_sha256"]}, indent=2))


if __name__ == "__main__":
    main()
