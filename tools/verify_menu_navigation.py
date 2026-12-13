"""Check recovered FE_CMenu navigation against the original GameCube instructions."""
import argparse
import hashlib
import json
import random
import struct
import subprocess
from pathlib import Path

from dol import Dol
from native_pc import validate_native_build
from ppc_harness import PowerPCMachine, ROOT, begin_report
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import UC_PPC_REG_3, UC_PPC_REG_LR, UC_PPC_REG_PC

MENU, CONTROLS, GLOBAL = 0x81260000, 0x81270000, 0x81210000
FUNCTIONS = {"constructor": (0x80013f80, None), "append": (0x80014024, None),
             "select": (0x8001432c, None), "next": (0x80014064, None),
             "previous": (0x800141c8, None), "get": (0x800143a8, "gpr")}
ORDER = list(FUNCTIONS)
EMPTY = 0xffffffff


def pointer(index):
    return 0 if index == EMPTY else CONTROLS + index * 0x100


def index(address):
    if not address:
        return EMPTY
    if address < CONTROLS or address >= CONTROLS + 0x800 or (address - CONTROLS) % 0x100:
        raise AssertionError(f"Original returned a foreign control pointer {address:#x}")
    return (address - CONTROLS) // 0x100


def words(data):
    return list(struct.unpack(">55I", data))


def encode(state):
    return struct.pack(">55I", *state)


def state_for(order, per_player=0):
    state = [EMPTY] * 6 + [per_player]
    state += [v for _ in range(8) for v in (1, 1, 0, 0, EMPTY, EMPTY)]
    if order:
        state[4:6] = [order[0], order[-1]]
        for i, node in enumerate(order):
            state[7 + node * 6 + 4:7 + node * 6 + 6] = [order[i + 1] if i + 1 < len(order) else EMPTY,
                                                      order[i - 1] if i else EMPTY]
    return state


class OriginalNavigation:
    def __init__(self):
        self.dol = Dol(ROOT / "baserom.dol")
        self.machine = PowerPCMachine(self.dol, FUNCTIONS)
        self.cpu = self.machine.cpu
        self.cpu.mem_write(0x801a5b44, struct.pack(">I", GLOBAL))
        self.cpu.mem_write(GLOBAL + 0x2d894, struct.pack(">I", 0x81250000))
        self.cpu.hook_add(UC_HOOK_CODE, self.hook, begin=0x8007aaac, end=0x8007aaac)
        self.sounds = []

    def hook(self, cpu, address, size, user):
        self.sounds.append(cpu.reg_read(UC_PPC_REG_3 + 1))
        cpu.reg_write(UC_PPC_REG_3, 0)
        cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))

    def call(self, operation, player, node, state):
        menu = bytearray(b"\xa5" * 0x60)
        for i in range(6):
            struct.pack_into(">I", menu, 16 + i * 4, pointer(state[i]))
        struct.pack_into(">2I", menu, 16 + 24, state[6], 0x80190b40)
        controls = bytearray(b"\x5a" * 0x800)
        for n in range(8):
            visible, enabled, blocked, selected, next_node, previous = state[7 + n * 6:13 + n * 6]
            for offset, value in [(0x44, visible), (0x48, enabled), (0x50, blocked), (0x4c, selected),
                                  (0x68, pointer(next_node)), (0x6c, pointer(previous))]:
                struct.pack_into(">I", controls, n * 0x100 + offset, value)
        self.cpu.mem_write(MENU - 16, bytes(menu))
        self.cpu.mem_write(CONTROLS, bytes(controls))
        self.sounds = []
        if operation == 0:
            result = self.machine.call(ORDER[operation], MENU)
        elif operation == 1:
            result = self.machine.call(ORDER[operation], MENU, pointer(node))
        elif operation == 2:
            result = self.machine.call(ORDER[operation], MENU, pointer(node), player)
        else:
            result = self.machine.call(ORDER[operation], MENU, player)
        actual_menu = bytes(self.cpu.mem_read(MENU - 16, len(menu)))
        actual_controls = bytes(self.cpu.mem_read(CONTROLS, len(controls)))
        # Check complete object regions, including all unmodeled bytes/canaries.
        allowed_menu = set(range(16, 16 + 0x1c))
        allowed_controls = {n * 0x100 + o + b for n in range(8) for o in (0x4c, 0x68, 0x6c) for b in range(4)}
        if any(a != b and i not in allowed_menu for i, (a, b) in enumerate(zip(menu, actual_menu))):
            raise AssertionError("Original navigation changed an unexpected menu byte")
        if any(a != b and i not in allowed_controls for i, (a, b) in enumerate(zip(controls, actual_controls))):
            raise AssertionError("Original navigation changed an unexpected control byte")
        output = [index(v) for v in struct.unpack_from(">6I", actual_menu, 16)]
        output.append(struct.unpack_from(">I", actual_menu, 16 + 0x18)[0])
        for n in range(8):
            control = actual_controls[n * 0x100:(n + 1) * 0x100]
            output += [struct.unpack_from(">I", control, o)[0] for o in (0x44, 0x48, 0x50, 0x4c)]
            output += [index(struct.unpack_from(">I", control, o)[0]) for o in (0x68, 0x6c)]
        return encode(output), index(result) if operation == 5 else EMPTY, self.sounds


class NativeNavigation:
    def __init__(self, executable):
        self.process = subprocess.Popen([str(executable), "--serve-menu-navigation"], stdin=subprocess.PIPE,
                                        stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))

    def call(self, operation, player, node, state):
        self.process.stdin.write(struct.pack(">3I", operation, player, node) + encode(state))
        self.process.stdin.flush()
        response = self.process.stdout.read(232)
        if len(response) != 232:
            raise RuntimeError("Native navigation server returned an incomplete response")
        status, result, sound = struct.unpack_from(">3I", response)
        return status, response[12:], result, [sound] if sound else []

    def close(self):
        self.process.stdin.close()
        self.process.wait(timeout=5)
        if self.process.returncode:
            raise RuntimeError(f"Navigation server exited with {self.process.returncode}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--native-exe", type=Path, required=True)
    args = parser.parse_args()
    report_path = ROOT / "build/pc/menu-navigation-verification.json"
    begin_report(report_path)
    executable, _, executable_sha256 = validate_native_build(args.native_exe)
    original, native = OriginalNavigation(), NativeNavigation(executable)
    rng = random.Random(0xFE14064)
    counts = {name: 0 for name in FUNCTIONS}
    sound_count = 0
    digest = hashlib.sha256()

    def compare(operation, state, player=0, node=0):
        nonlocal sound_count
        expected_state, expected_result, expected_sounds = original.call(operation, player, node, state)
        status, actual_state, actual_result, actual_sounds = native.call(operation, player, node, state)
        if status or (actual_state, actual_result, actual_sounds) != (expected_state, expected_result, expected_sounds):
            failure = {"operation": ORDER[operation], "player": player, "node": node, "input": state,
                       "expected_state": words(expected_state), "actual_state": words(actual_state),
                       "expected_result": expected_result, "actual_result": actual_result,
                       "expected_sounds": expected_sounds, "actual_sounds": actual_sounds, "status": status}
            (report_path.parent / "menu-navigation-failure.json").write_text(json.dumps(failure, indent=2) + "\n")
            raise AssertionError("Original/native menu navigation differs; see menu-navigation-failure.json")
        counts[ORDER[operation]] += 1
        sound_count += len(expected_sounds)
        digest.update(struct.pack(">3I", operation, player, node) + encode(state) + expected_state)
        return words(actual_state)

    rejected = 0
    try:
        # Constructor and append preserve control fields while establishing both links.
        for mode in (0, 1, 0xffffffff):
            for trial in range(16):
                order = list(range(8)); rng.shuffle(order)
                state = state_for(order, mode)
                state[:4] = [rng.randrange(8) for _ in range(4)]
                for node in range(8):
                    state[7 + node * 6 + 3] = rng.getrandbits(32)
                state = compare(0, state)
                state = compare(2, state, node=order[0])
                state = compare(2, state, player=1, node=order[0])
                for node in order:
                    state = compare(1, state, node=node)
                state = compare(2, state, node=order[0])
                for player in range(4):
                    compare(5, state, player)
        # Exhaust every eligibility mask for one through eight linked controls.
        # Visible is deliberately varied independently: original navigation ignores it.
        for length in range(1, 9):
            order = list(range(length)); rng.shuffle(order)
            for mask in range(1 << length):
                for mode in (0, 1):
                    for current in order:
                        state = state_for(order, mode)
                        state[:4] = [rng.choice(order) for _ in range(4)]
                        player = rng.randrange(4); state[player if mode else 0] = current
                        for i, node in enumerate(order):
                            base = 7 + node * 6
                            eligible = bool(mask & (1 << i))
                            state[base:base + 4] = [rng.choice([0, 1, 2, EMPTY]),
                                rng.choice([1, 2, EMPTY]) if eligible or i & 1 else 0,
                                0 if eligible else rng.choice([1, 2, EMPTY]), rng.choice([0, 1, 2, EMPTY])]
                        compare(3, state, player); compare(4, state, player)
        # Explicit selection ignores blocked/visible; get always uses the requested slot.
        # Unlinked owned controls are also valid targets, including an empty list.
        for order in ([], [0], [0, 1, 2]):
            for mode in (0, 1, EMPTY):
                for player in range(4):
                    for target in range(8):
                        state = state_for(order, mode)
                        state[:4] = [rng.choice(list(range(8)) + [EMPTY]) for _ in range(4)]
                        for node in range(8):
                            state[7 + node * 6 + 3] = rng.getrandbits(32)
                        state[7 + target * 6:7 + target * 6 + 3] = [0, rng.choice([0, 1, 2, EMPTY]), EMPTY]
                        output = compare(2, state, player, target)
                        compare(5, output, player)
        for length in range(1, 9):
            order = list(range(length)); rng.shuffle(order)
            for mode in (0, 1, EMPTY):
                for player in range(4):
                    for target in order:
                        for enabled in (0, 1, 2, EMPTY):
                            state = state_for(order, mode)
                            state[:4] = [rng.choice(order + [EMPTY]) for _ in range(4)]
                            for node in order:
                                base = 7 + node * 6
                                state[base:base + 4] = [0, 1, EMPTY, rng.getrandbits(32)]
                            state[7 + target * 6 + 1] = enabled
                            output = compare(2, state, player, target)
                            compare(5, output, player)
        # Long sequences retain shared flags, even when cursors select the same object.
        for trial in range(32):
            order = list(range(8)); rng.shuffle(order)
            state = state_for(order, trial & 1)
            state[:4] = [order[0]] * 4
            for step in range(128):
                node, player = rng.randrange(8), rng.randrange(4)
                state[7 + node * 6 + 1] = rng.randrange(2)
                state[7 + node * 6 + 2] = rng.randrange(2)
                state = compare(rng.choice([2, 3, 4, 5]), state, player, node)
        # Reject malformed graphs/indices and movement without an initialized cursor.
        valid = state_for([0, 1, 2]); valid[:4] = [0] * 4
        bad = []
        for slot, value in [(4, 8), (5, 1), (0, EMPTY), (0, 7), (7 + 2 * 6 + 4, 0), (7 + 1 * 6 + 5, 2)]:
            state = valid.copy(); state[slot] = value; bad.append((3, 0, 0, state))
        bad += [(3, 4, 0, valid), (2, 0, 8, valid), (2, 4, 0, valid), (1, 0, 1, valid),
                (1, 0, EMPTY, valid), (5, 4, 0, valid), (6, 0, 0, valid)]
        for operation, player, node, state in bad:
            if not native.call(operation, player, node, state)[0]:
                raise AssertionError("Native navigation accepted an invalid graph or operation")
            rejected += 1
    finally:
        native.close()
    sources = ["tools/verify_menu_navigation.py", "tools/ppc_harness.py", "tools/native_pc.py", "tools/dol.py"]
    report = {"status": "passed", "dol_sha1": original.dol.sha1, "executable_sha256": executable_sha256,
              "source_sha256": {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in sources},
              "functions": {name: hex(value[0]) for name, value in FUNCTIONS.items()},
              "calls_compared": counts, "total_calls": sum(counts.values()), "sound_requests_compared": sound_count,
              "eligibility_masks_exhausted": sum(1 << n for n in range(1, 9)), "stateful_steps": 32 * 128,
              "malformed_cases_rejected": rejected, "comparison_sha256": digest.hexdigest(),
              "scope": "Original FE_CMenu constructor, links, selection, next/previous and cursor getter; audio submission captured, no hardware controller polling or menu activation"}
    report_path.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({key: report[key] for key in ("status", "total_calls", "calls_compared", "sound_requests_compared", "malformed_cases_rejected")}, indent=2))
    print(report_path)


if __name__ == "__main__":
    main()
