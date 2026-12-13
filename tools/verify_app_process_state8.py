"""Differentially verify APP_Process's state-8 teardown/exit path."""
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

NAME, ORIGINAL_ENTRY, STATE8_JOIN = "APP_ProcessState8Path__Fv", 0x8000D8D4, 0x8000F0E8
REPORT = ROOT / "build/research/app-process-state8-verification.json"
GAME_PTR, GAME = 0x801A5B44, 0x80100000
SPECIAL_VFUNC_1, SPECIAL_VFUNC_2 = 0x800F0000, 0x800F0004
CAMERA_SERVICE = 0x8002A090
SERVICES = {
    "func_80008BA0": (0x80008BA0, 1), "func_80009234": (0x80009234, 1),
    "InformNewGameFrame__13CEventManager": (0x8000371C, 1),
    "TIME_UpdateGameFrameCounter__Fv": (0x80029F08, 0),
    "func_8002FC54": (0x8002FC54, 1), "func_8007AA58": (0x8007AA58, 1),
    "func_8003FB4C": (0x8003FB4C, 1), "StopShocks__12CPlayerShock": (0x800466EC, 1),
    "func_8005FA00": (0x8005FA00, 1), "Reset__4Csfx": (0x80055F30, 1),
    "func_8007AC50": (0x8007AC50, 1), "Shutdown__9CFrontEnd": (0x8001599C, 1),
    "CAM_SetViewMatrix__FP10PSR_MATRIXP5Vec3FN21": (CAMERA_SERVICE, 4),
}


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def build():
    zig, linker = load_default_tools()
    out = ROOT / "build/research"
    out.mkdir(parents=True, exist_ok=True)
    source = ROOT / "research/app_process_candidates.cpp"
    obj, elf, script = out / "app_process_candidates.o", out / "app_process_state8.elf", out / "app_process_state8.ld"
    script.write_text("SECTIONS { . = 0x81400000; .text : { *(.text*) } .rodata : { *(.rodata*) } .data : { *(.data*) } .bss : { *(.bss*) *(COMMON) } }\n" +
                      "\n".join(f"PROVIDE({name} = 0x{addr:08X});" for name, (addr, _) in SERVICES.items()) + "\n",
                      encoding="utf-8")
    env = os.environ.copy()
    for key, leaf in (("ZIG_GLOBAL_CACHE_DIR", "app-process-state8-zig-global-cache"),
                      ("ZIG_LOCAL_CACHE_DIR", "app-process-state8-zig-local-cache")):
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


def initial_memory(pause_mask, player_count, special_present, state3):
    match = 0x80140000
    pointers = {0x2D87C: 0x80141000, 0x2D880: 0x80142000 if special_present else 0,
                0x2D894: 0x80143000, 0x2D88C: 0x80144000, 0x2D888: 0x80145000,
                0x2D878: 0x80146000, 0x2D884: 0x80147000}
    data = {GAME_PTR: struct.pack(">I", GAME), 0x800FC1F0: struct.pack(">I", 0x80148000),
            0x800FC218: struct.pack(">I", 0x80149000), GAME + 0x500: struct.pack(">I", pause_mask),
            GAME + 0x518: struct.pack(">I", match), GAME + 0x2D874: bytes([player_count]),
            0x80194BB8: bytes((8, 8, 0, state3)), match + 0x433: bytes([9]), match + 0x434: bytes([0xA5])}
    for offset, pointer in pointers.items():
        data[GAME + offset] = struct.pack(">I", pointer)
    if special_present:
        data[0x80142000] = struct.pack(">I", 0x8014A000)
        data[0x8014A018] = struct.pack(">h", 4)
        data[0x8014A01C] = struct.pack(">I", SPECIAL_VFUNC_1)
        data[0x8014A020] = struct.pack(">h", -8)
        data[0x8014A024] = struct.pack(">I", SPECIAL_VFUNC_2)
    return data, match


class Runner:
    def __init__(self, machine, original):
        self.machine, self.cpu, self.original, self.trace = machine, machine.cpu, original, []
        for name, (address, argc) in SERVICES.items():
            def hook(uc, pc, size, user, label=name, target=address, count=argc, runner=self):
                if pc != target:
                    return
                args = tuple(uc.reg_read(UC_PPC_REG_3 + i) for i in range(count))
                if label == "CAM_SetViewMatrix__FP10PSR_MATRIXP5Vec3FN21":
                    vectors = tuple(bytes(uc.mem_read(pointer, 12)) for pointer in args[1:])
                    runner.trace.append((label, (args[0], *vectors)))
                else:
                    runner.trace.append((label, args))
            self.cpu.hook_add(UC_HOOK_CODE, hook)
        for vfunc, label in ((SPECIAL_VFUNC_1, "special_event_teardown_a"),
                             (SPECIAL_VFUNC_2, "special_event_teardown_b")):
            def vhook(uc, pc, size, user, target=vfunc, name=label, runner=self):
                if pc == target:
                    runner.trace.append((name, (uc.reg_read(UC_PPC_REG_3),)))
            self.cpu.hook_add(UC_HOOK_CODE, vhook)
        if original:
            self.cpu.hook_add(UC_HOOK_CODE, self.stop_hook)

    def stop_hook(self, uc, pc, size, user):
        if pc == STATE8_JOIN:
            uc.emu_stop()

    def run(self, initial):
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
        cpu.mem_write(SPECIAL_VFUNC_1, struct.pack(">I", 0x4E800020))
        cpu.mem_write(SPECIAL_VFUNC_2, struct.pack(">I", 0x4E800020))
        cpu.ctl_flush_tb()
        start = ORIGINAL_ENTRY if self.original else self.machine.symbols[NAME]
        cpu.emu_start(start, STOP, count=100000)
        target = STATE8_JOIN if self.original else STOP
        if cpu.reg_read(UC_PPC_REG_PC) != target:
            raise AssertionError(f"stopped at {cpu.reg_read(UC_PPC_REG_PC):#x}, expected {target:#x}")
        expected_sp = STACK - 0x108 if self.original else STACK
        if cpu.reg_read(UC_PPC_REG_1) != expected_sp:
            raise AssertionError("stack boundary mismatch")
        return list(self.trace)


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
    case_id = 0
    for pause_mask, player_count, special_present, state3 in itertools.product(
            (0, 0x100), (0, 1, 4), (False, True), (0, 1, 0x7F)):
        initial, match = initial_memory(pause_mask, player_count, special_present, state3)
        expected = original.run(initial)
        actual = candidate.run(initial)
        if expected != actual:
            raise AssertionError(f"trace mismatch case {case_id}: {expected!r} != {actual!r}")
        original_game = bytes(original.cpu.mem_read(GAME, 0x2D900))
        candidate_game = bytes(candidate.cpu.mem_read(GAME, 0x2D900))
        original_match = bytes(original.cpu.mem_read(match, 0x500))
        candidate_match = bytes(candidate.cpu.mem_read(match, 0x500))
        original_state = bytes(original.cpu.mem_read(0x80194BB8, 4))
        candidate_state = bytes(candidate.cpu.mem_read(0x80194BB8, 4))
        if original_game != candidate_game or original_match != candidate_match or original_state != candidate_state:
            raise AssertionError(f"global/state mismatch case {case_id}")
        cases.append({"pause_mask": pause_mask, "player_count": player_count,
                      "special_event_present": special_present, "previous_state3": state3,
                      "trace": [[name, [f"0x{x:08X}" if isinstance(x, int) else x.hex() for x in args]]
                                for name, args in expected],
                      "game_global_bytes_compared": 0x2D900,
                      "match_bytes_compared": 0x500,
                      "state_after": list(original_state)})
        case_id += 1
    report = {
        "status": "passed", "dol_sha1": dol.sha1,
        "source_sha256": {"baserom.dol": sha(dol_path), "research/app_process_candidates.cpp": sha(source),
                          "tools/verify_app_process_state8.py": sha(Path(__file__)),
                          "build/research/app_process_state8.ld": sha(script)},
        "elf_path": "build/research/app_process_state8.elf", "elf_sha256": sha(elf),
        "object_path": "build/research/app_process_candidates.o", "object_sha256": sha(obj),
        "per_function": {NAME: len(cases)}, "per_function_addresses": {NAME: ORIGINAL_ENTRY},
        "cases": cases, "compile_command": cc, "link_command": ld, "tool_versions": versions,
        "dependency_doubles": {name: {"address": f"0x{address:08X}", "behavior": "records call arguments and returns"}
                               for name, (address, _) in SERVICES.items() if name != "CAM_SetViewMatrix__FP10PSR_MATRIXP5Vec3FN21"} | {
                                   "special_event_teardown_a": {"address": f"0x{SPECIAL_VFUNC_1:08X}", "behavior": "records adjusted this pointer and returns"},
                                   "special_event_teardown_b": {"address": f"0x{SPECIAL_VFUNC_2:08X}", "behavior": "records adjusted this pointer and returns"},
                                   "CAM_SetViewMatrix__FP10PSR_MATRIXP5Vec3FN21": {"address": f"0x{CAMERA_SERVICE:08X}", "behavior": "records matrix pointer and input-vector bytes, then returns"}},
        "scope": "APP_Process state-8 teardown/exit branch through the common-tail join: ordered service/virtual-call traces, exact arguments, camera vector payloads, all 0x2D900 game-global bytes, 0x500 match bytes, four application-state bytes and stack boundary. Service internals are outside this orchestration claim; original memset executes in the reference and candidate uses an equivalent zero-initialized local vector. Other APP_Process states remain assembly.",
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": report["status"], "cases": len(cases), "report": str(REPORT),
                      "elf_sha256": report["elf_sha256"], "object_sha256": report["object_sha256"]}, indent=2))


if __name__ == "__main__":
    main()
