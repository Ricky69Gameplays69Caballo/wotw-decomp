"""Compare mode entry, availability, activation and destination settings with original CPU execution."""
import argparse
import copy
import hashlib
import json
import random
import struct
import subprocess
from pathlib import Path

from native_pc import validate_native_build
from ppc_harness import PowerPCMachine, ROOT, begin_report
from trace_frontend import FrontendTrace
from trace_fonts import GLOBAL, float_bits
from verify_menu_navigation import EMPTY, state_for
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import UC_PPC_REG_3, UC_PPC_REG_LR, UC_PPC_REG_PC

INPUT, PAD_ARRAY, PADS, SETTINGS = 0x81250000, 0x81250100, 0x81251000, 0x81260000
MODE, FRONT = 0x81270000, 0x81280000
COUNTER, FPS = 0x801740e0, 0x800fc960
FUNCTIONS = {"enter": (0x80016c48, None), "process": (0x80016ffc, "gpr")}
STATE_BYTES = 1884


def pointer(index):
    return 0 if index == EMPTY else MODE + 0x20 + index * 0x90


def index(address):
    if not address:
        return EMPTY
    n, remainder = divmod(address - MODE - 0x20, 0x90)
    if not 0 <= n < 8 or remainder:
        raise AssertionError(f"Unknown mode control pointer {address:#x}")
    return n


def pack(state):
    return (struct.pack(">69I", *state["navigation"], *state["heights"], *state["scales"]) + state["frontend"] +
            struct.pack(">18I", *state["game"], *state["connected"], *state["activity"], *state["pressed"],
                        state["teams"], state["language"], state["elapsed"], state["fps"]))


def unpack(data):
    values = struct.unpack_from(">69I", data)
    tail = struct.unpack_from(">18I", data, 1812)
    return {"navigation": list(values[:55]), "heights": list(values[55:62]), "scales": list(values[62:]),
            "frontend": data[276:1812], "game": list(tail[:2]), "connected": list(tail[2:6]),
            "activity": list(tail[6:10]), "pressed": list(tail[10:14]), "teams": tail[14],
            "language": tail[15], "elapsed": tail[16], "fps": tail[17]}


class ModeTrace:
    def __init__(self):
        initialized = FrontendTrace()
        self.dol, self.initial_mode = initialized.dol, initialized.initial_mode
        self.machine = PowerPCMachine(self.dol, FUNCTIONS)
        self.cpu = self.machine.cpu
        self.effects = []
        self.cpu.hook_add(UC_HOOK_CODE, self.hook)

    def reg(self, n):
        return self.cpu.reg_read(UC_PPC_REG_3 + n - 3)

    def finish(self, value=0):
        self.cpu.reg_write(UC_PPC_REG_3, value)
        self.cpu.reg_write(UC_PPC_REG_PC, self.cpu.reg_read(UC_PPC_REG_LR))

    def word(self, address):
        return struct.unpack(">I", self.cpu.mem_read(address, 4))[0]

    def hook(self, cpu, address, size, user):
        if address == 0x80014408:
            if self.reg(3) != MODE:
                raise AssertionError("Mode renderer received a foreign object")
            self.effects.append([1, 0, 0]); self.finish(4)
        elif address == 0x80029ed8:
            self.effects.append([2, 0, 0]) # Execute original reset body.
        elif address == 0x80029ff0:
            self.effects.append([3, self.word(COUNTER), 0]) # Execute original getter body.
        elif address == 0x8000650c:
            player, key = self.reg(5), self.reg(4)
            if self.reg(3) != INPUT or player >= 4 or key not in (1, 5, 6):
                raise AssertionError("Unexpected input query")
            self.effects.append([4, player, key]); self.finish(bool(self.input["pressed"][player] & (1 << key)))
        elif address == 0x8007aaac:
            self.effects.append([5, self.reg(4), 0]); self.finish()

    def call(self, operation, state):
        self.input, self.effects = state, []
        nav = state["navigation"]
        mode = bytearray(self.initial_mode)
        for slot in range(6):
            struct.pack_into(">I", mode, slot * 4, pointer(nav[slot]))
        struct.pack_into(">I", mode, 0x18, nav[6])
        for node in range(8):
            at = 0x20 + node * 0x90
            visible, enabled, blocked, selected, nxt, prev = nav[7 + node * 6:13 + node * 6]
            for offset, value in [(0x44, visible), (0x48, enabled), (0x50, blocked), (0x4c, selected),
                                  (0x68, pointer(nxt)), (0x6c, pointer(prev))]:
                struct.pack_into(">I", mode, at + offset, value)
            if node < 7:
                struct.pack_into(">2I", mode, at + 0x74, state["heights"][node], state["scales"][node])
        guarded = b"\xa5" * 16 + mode + b"\x5a" * 16
        self.cpu.mem_write(MODE - 16, bytes(guarded))
        global_data = bytearray(b"\x6b" * 0x2d900)
        for offset, value in [(0x4fc, INPUT), (0x518, FRONT), (0x51c, SETTINGS), (0x2d894, 0x81290000),
                              (0x2d8a0, state["game"][1])]:
            struct.pack_into(">I", global_data, offset, value)
        global_data[0x2c9] = state["game"][0]
        self.cpu.mem_write(GLOBAL, bytes(global_data))
        self.cpu.mem_write(0x801a5b44, struct.pack(">I", GLOBAL))
        self.cpu.mem_write(FRONT - 16, b"\xaa" * 16 + state["frontend"] + b"\x55" * 16)
        self.cpu.mem_write(INPUT, struct.pack(">I", PAD_ARRAY))
        self.cpu.mem_write(PAD_ARRAY, struct.pack(">4I", *[PADS + n * 0x100 for n in range(4)]))
        for n in range(4):
            self.cpu.mem_write(PADS + n * 0x100 + 0xd0, struct.pack(">I", state["connected"][n]))
            self.cpu.mem_write(PADS + n * 0x100 + 0xcc, struct.pack(">H", state["activity"][n]))
        self.cpu.mem_write(SETTINGS + 0xa4, struct.pack(">I", state["teams"]))
        self.cpu.mem_write(0x8010d138, bytes([state["language"]]))
        self.cpu.mem_write(COUNTER, struct.pack(">I", state["elapsed"]))
        self.cpu.mem_write(FPS, struct.pack(">I", state["fps"]))
        destination = self.machine.call("process" if operation else "enter", MODE)
        changed_mode = bytes(self.cpu.mem_read(MODE - 16, len(guarded)))
        changed_global = bytes(self.cpu.mem_read(GLOBAL, len(global_data)))
        changed_front = bytes(self.cpu.mem_read(FRONT - 16, 0x620))
        if changed_mode[:16] != guarded[:16] or changed_mode[-16:] != guarded[-16:]:
            raise AssertionError("Original mode exceeded object bounds")
        if changed_front[:16] != b"\xaa" * 16 or changed_front[-16:] != b"\x55" * 16:
            raise AssertionError("Original mode exceeded frontend bounds")
        expected_global = bytearray(global_data)
        for offset, count in [(0x2c9, 1), (0x2d8a0, 4)]:
            expected_global[offset:offset + count] = changed_global[offset:offset + count]
        if changed_global != expected_global:
            raise AssertionError("Original mode changed an unmodeled game-global field")
        actual_mode = changed_mode[16:-16]
        expected_mode = bytearray(mode)
        for offset in range(0, 24, 4):
            expected_mode[offset:offset + 4] = actual_mode[offset:offset + 4]
        for node in range(8):
            for offset in (0x48, 0x4c, 0x50, 0x74, 0x78) if node < 7 else (0x48, 0x4c, 0x50):
                at = 0x20 + node * 0x90 + offset
                expected_mode[at:at + 4] = actual_mode[at:at + 4]
        if expected_mode != actual_mode:
            raise AssertionError("Original mode changed an unmodeled menu field")
        output = copy.deepcopy(state)
        output["navigation"] = [index(v) for v in struct.unpack_from(">6I", actual_mode)] + [struct.unpack_from(">I", actual_mode, 0x18)[0]]
        for node in range(8):
            at = 0x20 + node * 0x90
            output["navigation"] += [struct.unpack_from(">I", actual_mode, at + o)[0] for o in (0x44, 0x48, 0x50, 0x4c)]
            output["navigation"] += [index(struct.unpack_from(">I", actual_mode, at + o)[0]) for o in (0x68, 0x6c)]
        for key, offset in [("heights", 0x74), ("scales", 0x78)]:
            output[key] = [struct.unpack_from(">I", actual_mode, 0x20 + n * 0x90 + offset)[0] for n in range(7)]
        output["frontend"] = changed_front[16:-16]
        output["game"] = [changed_global[0x2c9], struct.unpack_from(">I", changed_global, 0x2d8a0)[0]]
        output["elapsed"] = self.word(COUNTER)
        return pack(output), destination if operation else 4, self.effects


class NativeMode:
    def __init__(self, executable):
        self.process = subprocess.Popen([str(executable), "--serve-mode-menu"], stdin=subprocess.PIPE,
                                        stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))

    def call(self, operation, state):
        self.process.stdin.write(struct.pack(">I", operation) + pack(state)); self.process.stdin.flush()
        header = self.process.stdout.read(12)
        if len(header) != 12:
            raise AssertionError("Native mode server returned an incomplete header")
        status, destination, count = struct.unpack(">3I", header)
        if count > 64:
            raise AssertionError("Unexpected mode effect count")
        data = self.process.stdout.read(STATE_BYTES)
        effects = [list(struct.unpack(">3I", self.process.stdout.read(12))) for _ in range(count)]
        if len(data) != STATE_BYTES:
            raise AssertionError("Native mode server returned incomplete state")
        return status, data, destination, effects

    def close(self):
        self.process.stdin.close(); self.process.wait(timeout=5)
        if self.process.returncode:
            raise AssertionError(f"Native mode server exited with {self.process.returncode}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--native-exe", type=Path, required=True)
    args = parser.parse_args()
    report_path = ROOT / "build/pc/mode-menu-verification.json"; begin_report(report_path)
    executable, _, sha256 = validate_native_build(args.native_exe)
    trace, native = ModeTrace(), NativeMode(executable)
    rng = random.Random(0xFE16FFC)
    counts, destinations, effect_counts = [0, 0], {}, {}
    digest = hashlib.sha256()

    def fixture(order=None, policy=0, selection=0):
        order = [0, 1, 2, 6, 7] if order is None else order
        nav = state_for(order, policy); nav[:4] = [selection] * 4
        for n in range(8):
            nav[7 + n * 6:7 + n * 6 + 4] = [rng.choice([0, 1, EMPTY]), int(n < 7), 0, int(n == selection)]
        front = bytearray(rng.randbytes(0x600)); struct.pack_into(">I", front, 0x5c, 0)
        return {"navigation": nav, "heights": [float_bits(rng.uniform(.01, .1)) for _ in range(7)],
                "scales": [float_bits(rng.uniform(.8, 1.3)) for _ in range(7)], "frontend": bytes(front),
                "game": [rng.randrange(256), rng.getrandbits(32)], "connected": [1, 1, 0, 0],
                "activity": [0] * 4, "pressed": [0] * 4, "teams": 1, "language": 0, "elapsed": 7, "fps": 60}

    def compare(operation, state):
        expected = trace.call(operation, state)
        status, data, destination, effects = native.call(operation, state)
        if status or (data, destination, effects) != expected:
            expected_data, expected_destination, expected_effects = expected
            failure = {"operation": operation, "status": status, "input_hex": pack(state).hex(),
                       "expected_hex": expected_data.hex(), "actual_hex": data.hex(),
                       "expected_destination": expected_destination, "actual_destination": destination,
                       "expected_effects": expected_effects, "actual_effects": effects}
            (report_path.parent / "mode-menu-failure.json").write_text(json.dumps(failure, indent=2) + "\n")
            raise AssertionError("Mode menu differs; see mode-menu-failure.json")
        counts[operation] += 1
        destinations[str(destination)] = destinations.get(str(destination), 0) + int(operation == 1)
        for kind, a, b in effects:
            effect_counts[str(kind)] = effect_counts.get(str(kind), 0) + 1
        digest.update(struct.pack(">I", operation) + pack(state) + data + struct.pack(">I", destination))
        return unpack(data)

    rejected = 0
    try:
        # Language, pad availability, permission and both player-policy branches.
        for language in [0, 1, 2, 3, 4, 5, 6, 255]:
            for connected in range(16):
                for teams in (0, 1, EMPTY):
                    for policy in (0, 1):
                        for selection in (0, 5):
                            state = fixture(list(range(8)), policy, selection)
                            state.update(language=language, connected=[(connected >> n) & 1 for n in range(4)], teams=teams)
                            compare(0, state)
        # Each mode and footer, each activating pad, all direction/select combinations.
        for selection in range(8):
            for player in range(4):
                for mask in range(8):
                    for policy in (0, 1):
                        state = fixture(list(range(8)), policy, selection)
                        state["pressed"][player] = sum(1 << key for bit, key in enumerate((6, 5, 1)) if mask & (1 << bit))
                        compare(1, state)
        # Fade suppression, exact timeout equality, wraparound and activity resets.
        for fps in (0, 1, 30, 60, 0x80000000, EMPTY):
            for elapsed in ((fps * 30 - 1) & EMPTY, (fps * 30) & EMPTY, (fps * 30 + 1) & EMPTY):
                for busy in (0, 1, EMPTY):
                    for activity in (None, 0, 1, 2, 3):
                        state = fixture(); state.update(fps=fps, elapsed=elapsed)
                        front = bytearray(state["frontend"]); struct.pack_into(">I", front, 0x5c, busy); state["frontend"] = bytes(front)
                        state["pressed"] = [1 << 1] * 4
                        if activity is not None:
                            state["activity"][activity] = 65535
                        compare(1, state)
        for trial in range(1000):
            order = list(range(8)); rng.shuffle(order)
            state = fixture(order, trial & 1, rng.randrange(8))
            state["navigation"][:4] = [rng.randrange(8) for _ in range(4)]
            state.update(teams=rng.choice([0, 1, EMPTY]), language=rng.randrange(256),
                         connected=[rng.choice([0, 1, EMPTY]) for _ in range(4)],
                         activity=[rng.choice([0, 1, 65535]) for _ in range(4)],
                         pressed=[rng.getrandbits(32) for _ in range(4)], elapsed=rng.getrandbits(32))
            compare(trial & 1, state)
        # Retain settings/cursors across successive activation and entry calls.
        for trial in range(16):
            state = fixture(list(range(8)), trial & 1)
            for step in range(32):
                state["elapsed"] = (state["elapsed"] + 1) & EMPTY
                state["pressed"] = [rng.choice([0, 1 << 5, 1 << 6, 1 << 1]) for _ in range(4)]
                state["activity"] = [int(bool(v)) for v in state["pressed"]]
                state = compare(int(step % 7 != 0), state)
        valid = fixture()
        for key, value in [("language", 256), ("game", [256, 0]), ("activity", [65536, 0, 0, 0]),
                           ("heights", [float_bits(float('nan'))] * 7), ("scales", [0] * 7)]:
            state = copy.deepcopy(valid); state[key] = value
            if not native.call(0, state)[0]:
                raise AssertionError("Native mode accepted malformed state")
            rejected += 1
        if not native.call(2, valid)[0]:
            raise AssertionError("Native mode accepted an unknown operation")
        rejected += 1
    finally:
        native.close()
    sources = ["tools/verify_mode_menu.py", "tools/verify_menu_navigation.py", "tools/trace_frontend.py", "tools/trace_fonts.py",
               "tools/ppc_harness.py", "tools/native_pc.py", "tools/dol.py"]
    report = {"status": "passed", "dol_sha1": trace.dol.sha1, "executable_sha256": sha256,
              "source_sha256": {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in sources},
              "functions": {name: hex(value[0]) for name, value in FUNCTIONS.items()}, "entry_cases": counts[0],
              "process_cases": counts[1], "total_calls": sum(counts), "destination_counts": destinations,
              "effect_counts": effect_counts, "stateful_steps": 512, "malformed_cases_rejected": rejected,
              "comparison_sha256": digest.hexdigest(),
              "scope": "Mode control logic and complete frontend/configuration writes; original connection/activity and clock helpers execute; rendering, key polling and audio submission captured at boundaries; destination screens/gameplay remain unfinished"}
    report_path.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({key: report[key] for key in ("status", "entry_cases", "process_cases", "total_calls", "destination_counts", "effect_counts")}, indent=2))
    print(report_path)


if __name__ == "__main__":
    main()
