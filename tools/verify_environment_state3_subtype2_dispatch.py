"""Verify selected powerup/mine dispatch after the subtype-2 player scan."""
import hashlib
import json
import random
import struct
import sys
from pathlib import Path

from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_4,
                               UC_PPC_REG_FPR1, UC_PPC_REG_LR, UC_PPC_REG_MSR,
                               UC_PPC_REG_PC)
sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol
from ppc_harness import ROOT, STOP, STACK, PowerPCMachine, compile_cpp, load_default_tools

NAME = "Func80031FBCState3Subtype2PostSelectionPath"
START = 0x80031FBC
MAGNITUDE = 0x800037C0
UPDATE_STAT = 0x80047C9C
RANDOM = 0x80004C18
PICKUP = 0x80043434
DESTROY = 0x80030E64
START_SOUND = 0x8007B844
RELEASE_SOUND = 0x8007C2F0
STAND_ON_MINE = 0x80043C64
ENV = 0x81300000
ENV_SIZE = 0x60000
TABLE = 0x22AC
STRIDE = 0x1BB0
GAME = 0x81410000
GAME_GLOBAL = 0x801A5B44
SUBOBJECT = 0x81450000
AUDIO = 0x81460000
REPORT = ROOT / "build/research/environment-state3-subtype2-dispatch-verification.json"


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def fbits(value):
    return struct.unpack(">I", struct.pack(">f", value))[0]


def install_hooks(machine, state):
    hooks = {RANDOM, PICKUP, DESTROY, START_SOUND, RELEASE_SOUND, STAND_ON_MINE}

    def callback(cpu, address, size, user_data):
        if address == MAGNITUDE:
            state["magnitudes"].append(address)
            return
        if address not in hooks:
            return
        lr = cpu.reg_read(UC_PPC_REG_LR)
        r3 = cpu.reg_read(UC_PPC_REG_3)
        r4 = cpu.reg_read(UC_PPC_REG_3 + 1)
        r5 = cpu.reg_read(UC_PPC_REG_3 + 2)
        r6 = cpu.reg_read(UC_PPC_REG_3 + 3)
        event = {"address": address}
        if address == RANDOM:
            event["args"] = (r3, r4)
            cpu.reg_write(UC_PPC_REG_3, state["random_result"])
        elif address == PICKUP:
            event["args"] = (r3, r4, cpu.reg_read(UC_PPC_REG_FPR1))
            cpu.reg_write(UC_PPC_REG_3, 0x456789AB)
        elif address == DESTROY:
            event["args"] = (r3, r4, r5, r6)
            cpu.reg_write(UC_PPC_REG_3, 0x456789AB)
        elif address == START_SOUND:
            state["sound_handle"] = r3
            event["args"] = ("stack_handle", r4, r5)
            cpu.reg_write(UC_PPC_REG_3, 0x456789AB)
        elif address == RELEASE_SOUND:
            event["args"] = ("stack_handle", r3 == state["sound_handle"])
            cpu.reg_write(UC_PPC_REG_3, 0x456789AB)
        elif address == STAND_ON_MINE:
            event["args"] = (r3, cpu.reg_read(UC_PPC_REG_FPR1))
            cpu.reg_write(UC_PPC_REG_3, 0x456789AB)
        state["events"].append(event)
        cpu.reg_write(UC_PPC_REG_PC, lr)

    for address in hooks | {MAGNITUDE}:
        machine.cpu.hook_add(UC_HOOK_CODE, callback, begin=address, end=address)


def setup(machine, case, slot, kind, player_index, stat_initial, random_result):
    cpu = machine.cpu
    for i in range(32):
        cpu.reg_write(UC_PPC_REG_0 + i, (0x32000000 | (i << 12) | case) & 0xFFFFFFFF)
    for i in range(25, 32):
        cpu.reg_write(UC_PPC_REG_FPR1 + i - 1, 0x3FF0000000000000 + i + case)
    cpu.reg_write(UC_PPC_REG_1, STACK)
    cpu.reg_write(UC_PPC_REG_LR, STOP)
    cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
    body = bytearray([0x39]) * ENV_SIZE
    off = TABLE + slot * STRIDE
    body[off + 0x1BA4] = 3
    body[off + 0x1BA7] = 2
    body[off + 0x1B94:off + 0x1B98] = struct.pack(">I", SUBOBJECT)
    body[off + 0x1B6C:off + 0x1B78] = struct.pack(">fff", 0.0, 0.0, 0.0)
    cpu.mem_write(ENV, bytes(body))
    cpu.mem_write(GAME_GLOBAL, struct.pack(">I", GAME))
    cpu.mem_write(GAME + 0x2D874, bytes([player_index + 1]))
    cpu.mem_write(GAME + 0x2D894, struct.pack(">I", AUDIO))
    cpu.mem_write(SUBOBJECT + 0x7B, bytes([kind]))
    cpu.mem_write(SUBOBJECT + 0x7C, b"\x02")
    for index in range(player_index + 1):
        player = GAME + 0x520 + index * 0xB400
        if index == player_index:
            cpu.mem_write(player + 0xB388, struct.pack(">I", 0x81470000 + index))
            cpu.mem_write(player + 0xB38C, struct.pack(">I", 0x81471000 + index))
            cpu.mem_write(player + 0xB8A3, b"\x00")
            cpu.mem_write(player + 0xB820, struct.pack(">fff", 1.0, 0.0, 0.0))
        else:
            cpu.mem_write(player + 0xB388, b"\x00\x00\x00\x00")
            cpu.mem_write(player + 0xB38C, struct.pack(">I", 0x81471000 + index))
    selected_player = GAME + 0x520 + player_index * 0xB400
    cpu.mem_write(selected_player + 0x87BC + 0x24, struct.pack(">f", stat_initial))
    cpu.reg_write(UC_PPC_REG_3, ENV)
    cpu.reg_write(UC_PPC_REG_4, slot)


def run(machine, symbol, case, args, state):
    state["events"].clear()
    state["magnitudes"].clear()
    state["sound_handle"] = None
    state["random_result"] = args[4]
    setup(machine, case, *args)
    if symbol == "original":
        start = START
    else:
        start = machine.symbols[symbol]
    machine.cpu.ctl_flush_tb()
    try:
        machine.cpu.emu_start(start, STOP, count=200000)
    except Exception as error:
        raise RuntimeError(f"{symbol} case {case} stopped at 0x{machine.cpu.reg_read(UC_PPC_REG_PC):08X}: {error}") from error
    if machine.cpu.reg_read(UC_PPC_REG_PC) != STOP:
        raise AssertionError("execution did not return within instruction budget")
    env_bytes = bytes(machine.cpu.mem_read(ENV, ENV_SIZE))
    player_index = args[2]
    player = GAME + 0x520 + player_index * 0xB400
    stat_bytes = bytes(machine.cpu.mem_read(player + 0x87BC, 0x40))
    saved_gpr = tuple(machine.cpu.reg_read(UC_PPC_REG_0 + i) for i in range(14, 32))
    saved_fpr = tuple(machine.cpu.reg_read(UC_PPC_REG_FPR1 + i - 1) for i in range(25, 32))
    stack = machine.cpu.reg_read(UC_PPC_REG_1)
    return (env_bytes, stat_bytes, saved_gpr, saved_fpr, stack,
            list(state["events"]), len(state["magnitudes"]))


def main():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text('{"status":"not_verified","reason":"run in progress or failed"}\n')
    dol = Dol(ROOT / "baserom.dol")
    zig, linker = load_default_tools()
    elf, commands = compile_cpp(zig, linker, "environment_process_paths")
    original = PowerPCMachine(dol, {"original": (START, None)})
    candidate = PowerPCMachine(dol, {NAME: (0, None)}, elf=elf)
    original_state = {"events": [], "magnitudes": [], "sound_handle": None, "random_result": 0}
    candidate_state = {"events": [], "magnitudes": [], "sound_handle": None, "random_result": 0}
    install_hooks(original, original_state)
    install_hooks(candidate, candidate_state)
    rng = random.Random(0x324A0)
    cases = []
    for slot in range(50):
        for stat in (0.0, 7.0, 9.0, 11.0):
            cases.append((slot, 5, slot % 4, stat, 0))
        cases.extend((slot, 6, slot % 4, 0.0, roll) for roll in (0, 1))
        cases.append((slot, 8, slot % 4, 0.0, 0))
    for _ in range(128):
        cases.append((rng.randrange(50), rng.choice((5, 6, 8)), rng.randrange(4),
                      rng.choice((0.0, 1.0, 7.0, 9.0, 11.0)), rng.randrange(2)))
    for n, (slot, kind, player_index, stat_initial, random_result) in enumerate(cases):
        args = (slot, kind, player_index, stat_initial, random_result)
        expected = run(original, "original", n, args, original_state)
        actual = run(candidate, NAME, n, args, candidate_state)
        if expected != actual:
            raise AssertionError(f"case {n}, slot={slot}, kind={kind}, player={player_index}: calls {expected[5]} != {actual[5]}")
        addresses = [e["address"] for e in expected[5]]
        if kind == 5:
            wanted = [START_SOUND, RELEASE_SOUND, DESTROY]
        elif kind == 6:
            wanted = [RANDOM, PICKUP, DESTROY]
        else:
            wanted = [DESTROY, STAND_ON_MINE]
        if addresses != wanted:
            raise AssertionError(f"case {n}: callback order {addresses}, expected {wanted}")
    report = {
        "status": "passed", "dol_sha1": dol.sha1, "cases": len(cases),
        "scope": "Full pristine-DOL func_80031FBC executions through selected state-3/subtype-2 pickup/mine dispatch. Tests object kinds 5, 6, 8, all 50 object slots, four player-record positions, powerup-stat clamp inputs and both deterministic random choices. Captures StartGenericSound/musunk, PickupPowerup/StandOnMine, DUN_RandomNumber and DestroyObject arguments at entry; executes the separately verified func_80047C9C player-stat helper. Compares environment memory, changed player-stat memory, saved registers and stack. Hooked callee internals are outside this dispatch-path claim.",
        "hooked_dependencies": [
            {"name": "StartGenericSound__6CAudioi", "address": f"0x{START_SOUND:08X}"},
            {"name": "musunk_FUN_8007c2f0", "address": f"0x{RELEASE_SOUND:08X}"},
            {"name": "DUN_RandomNumber__Fii", "address": f"0x{RANDOM:08X}"},
            {"name": "PickupPowerup__7CPlayerfUc", "address": f"0x{PICKUP:08X}"},
            {"name": "DestroyObject__12CEnvironmentUcUcb", "address": f"0x{DESTROY:08X}"},
            {"name": "StandOnMine__7CPlayerf", "address": f"0x{STAND_ON_MINE:08X}"}],
        "executed_dependencies": [{"name": "func_80047C9C", "address": f"0x{UPDATE_STAT:08X}", "treatment": "original DOL; separately reconstructed and verified"}],
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
                          "research/environment_process_paths.cpp": sha(ROOT / "research/environment_process_paths.cpp"),
                          "research/environment_process_paths.ld": sha(ROOT / "research/environment_process_paths.ld"),
                          str(Path(__file__).relative_to(ROOT)): sha(Path(__file__))},
        "elf_path": str(elf.relative_to(ROOT)), "elf_sha256": sha(elf),
        "compile_commands": commands,
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({"status": "passed", "cases": len(cases), "report": str(REPORT)}, indent=2))


if __name__ == "__main__":
    main()
