"""Compare event-manager C++ with game code, including real nested callbacks."""
import argparse
import hashlib
import importlib.metadata
import json
import random
import struct
import subprocess
from pathlib import Path

from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import UC_PPC_REG_3
from dol import Dol
from ppc_harness import ROOT, PowerPCMachine, compile_cpp, begin_report, load_default_tools
from native_pc import NativeEventMachine

FUNCTIONS = {
    "__13CEventManager": (0x800034a0, "gpr"),
    "ResetClockAndQueues__13CEventManager": (0x800034e0, None),
    "ResetAll__13CEventManager": (0x80003508, None),
    "ResetEventHandlers__13CEventManager": (0x8000353c, None),
    "ClearDelayedQueue__13CEventManager": (0x80003564, None),
    "AttachEventHandler__13CEventManagerUiPFUiUiUi_v": (0x8000358c, None),
    "PostEvent__13CEventManagerUiUiUi": (0x80003604, None),
    "AddDelayedEventToQueue__13CEventManagerUiUiUiUi": (0x80003694, None),
    "PostEventFrameDelayed__13CEventManagerUiUiUiUi": (0x800036e8, None),
    "InformNewGameFrame__13CEventManager": (0x8000371c, None),
}
CONSTRUCT, RESET_CLOCK, RESET_ALL, RESET_HANDLERS, CLEAR_QUEUE, ATTACH, POST, ADD, DELAY, TICK = FUNCTIONS
REGION, MANAGER, CONFIG = 0x81200000, 0x81200100, 0x81201000
EXTENT = 0x1bc


class EventMachine(PowerPCMachine):
    def __init__(self, dol, elf, original=False):
        # The original machine also loads the harness callbacks; its event
        # entry points and their internal calls still use original game code.
        super().__init__(dol, FUNCTIONS, elf, use_original_symbols=original)
        self.callbacks = [self.elf_symbols[f"fixture_callback{i}"] for i in range(8)]
        self.callback_ids = {address: i for i, address in enumerate(self.callbacks)}
        self.trace = []
        self.cpu.hook_add(UC_HOOK_CODE, self.on_callback,
                          begin=min(self.callbacks), end=max(self.callbacks))

    def on_callback(self, cpu, address, size, user_data):
        if address in self.callback_ids:
            arguments = tuple(cpu.reg_read(UC_PPC_REG_3 + i) for i in range(3))
            self.trace.append((self.callback_ids[address], *arguments))

    def write(self, offset, *words):
        self.cpu.mem_write(MANAGER + offset, struct.pack(">" + "I" * len(words), *words))

    def word(self, offset):
        return struct.unpack(">I", self.cpu.mem_read(MANAGER + offset, 4))[0]

    def snapshot(self):
        memory = bytes(self.cpu.mem_read(REGION, 0x1000))
        operations = bytearray(self.cpu.mem_read(CONFIG, 8 * 32))
        # Fixture target pointers differ because each machine calls its own
        # implementation. All other configuration/effects must be identical.
        for i in range(8):
            operations[i * 32 + 24:i * 32 + 28] = b"\0" * 4
        return memory, bytes(operations)


class Comparison:
    def __init__(self, original, candidate, native=None):
        self.machines = (original, candidate, native) if native else (original, candidate)
        self.original = original
        self.counts = dict.fromkeys(FUNCTIONS, 0)
        self.cases = []
        self.callbacks = 0
        self.random = random.Random(0x45564e54)

    def case(self, label, frame=0):
        self.cases.append(label)
        # Random payloads and guards expose accidental extra initialization.
        raw = self.random.randbytes(0x1000)
        for machine in self.machines:
            machine.cpu.mem_write(REGION, raw)
            machine.cpu.mem_write(CONFIG, bytes(8 * 32))
            machine.trace.clear()
        self.call(CONSTRUCT)
        self.write(0, frame)

    def write(self, offset, *words):
        for machine in self.machines:
            machine.write(offset, *words)

    def handler(self, slot, mask, callback, used=1):
        self.write(4 + slot * 4, used)
        for machine in self.machines:
            machine.write(0x54 + slot * 8, mask, machine.callbacks[callback])

    def queue(self, slot, frame, event, argument1=0, argument2=0, free=0):
        self.write(0xf4 + slot * 4, free)
        self.write(0x11c + slot * 16, frame, event, argument1, argument2)

    def operation(self, callback, mode, slot=0, event=0, argument1=0,
                  argument2=0, value=0, target=None, remaining=1,
                  callback_argument=None):
        for machine in self.machines:
            pointer = machine.symbols[target] if target else 0
            arg = machine.callbacks[callback_argument] if callback_argument is not None else argument1
            data = struct.pack(">8I", mode, slot, event, arg, argument2, value, pointer, remaining)
            machine.cpu.mem_write(CONFIG + callback * 32, data)

    def call(self, name, *args, expected_trace=None):
        traces, results = [], []
        for machine in self.machines:
            machine.trace.clear()
            results.append(machine.call(name, MANAGER, *args))
            traces.append(list(machine.trace))
        label = f"{self.cases[-1]}: {name}{args}"
        if any(result != results[0] for result in results[1:]):
            raise AssertionError(f"{label}: return mismatch {results}")
        if any(trace != traces[0] for trace in traces[1:]):
            raise AssertionError(f"{label}: callback traces differ {traces}")
        expected_state = self.machines[0].snapshot()
        if any(machine.snapshot() != expected_state for machine in self.machines[1:]):
            raise AssertionError(f"{label}: object, guards, or fixture effects differ")
        if expected_trace is not None and traces[0] != expected_trace:
            raise AssertionError(f"{label}: original trace {traces[0]}, expected {expected_trace}")
        self.counts[name] += 1
        self.callbacks += len(traces[0])
        return traces[0]

    def attach(self, mask, callback):
        self.call(ATTACH, mask, self.original.callbacks[callback])


def targeted_cases(test):
    test.case("constructor and reset effects")
    assert test.original.word(0) == 0
    assert all(test.original.word(4 + i * 4) == 0 for i in range(20))
    assert all(test.original.word(0xf4 + i * 4) == 1 for i in range(10))
    for i in range(20):
        test.handler(i, i, i % 8, used=0xffffffff)
    for i in range(10):
        test.queue(i, 123, 0x101, i, ~i & 0xffffffff)
    test.write(0, 31999)
    test.call(RESET_CLOCK)
    assert test.original.word(4) == 0xffffffff
    test.call(RESET_HANDLERS)
    test.call(CLEAR_QUEUE)
    test.call(RESET_ALL)

    for vacancy in range(20):
        test.case(f"first available handler slot {vacancy}")
        for i in range(20):
            test.handler(i, i, i % 8, used=0 if i == vacancy else 0x80000000)
        test.attach(0x12345678, 2)
        assert test.original.word(4 + vacancy * 4) == 1
        assert test.original.word(0x54 + vacancy * 8) == 0x12345678
    test.case("full handler table silently drops attachment")
    for i in range(20):
        test.handler(i, i, i % 8)
    before = test.original.snapshot()
    test.attach(0xffffffff, 7)
    assert test.original.snapshot() == before

    test.case("mask containment and zero category")
    for slot, mask in enumerate([0, 1, 2, 3, 0xffffffff, 0x00800000]):
        test.handler(slot, mask, slot, used=0x80000000)
    for event, ids in [(0, [0, 1, 2, 3, 4, 5]), (0xff, [0, 1, 2, 3, 4, 5]),
                       (0x101, [1, 3, 4]), (0x201, [2, 3, 4]), (0x301, [3, 4]),
                       (0x80000001, [4, 5]), (0xffffffff, [4])]:
        test.call(POST, event, 0x12345678, 0xfedcba98,
                  expected_trace=[(i, event, 0x12345678, 0xfedcba98) for i in ids])

    test.case("all twenty handlers and all ten due queue slots")
    for slot in range(20):
        test.handler(slot, 0xffffffff, slot % 8)
    test.call(POST, 0x101, 1, 2,
              expected_trace=[(slot % 8, 0x101, 1, 2) for slot in range(20)])
    for slot in range(10):
        test.queue(slot, 0, 0x101, slot, 0xffffffff - slot)
    test.call(TICK, expected_trace=[(handler % 8, 0x101, slot, 0xffffffff - slot)
                                    for slot in range(10) for handler in range(20)])

    test.case("queue capacity and payload preservation")
    for i in range(10):
        test.write(0xf4 + i * 4, 0x80000000)
    for i in range(10):
        test.call(ADD, 0x101 + i, i, 0xffffffff - i, i)
        assert test.original.word(0xf4 + i * 4) == 0
        assert test.original.word(0x11c + i * 16) == i
    before = test.original.snapshot()
    test.call(ADD, 0xdeadbeef, 1, 2, 0xffffffff)
    test.call(DELAY, 0xdeadbeef, 1, 2, 0xffffffff)
    assert test.original.snapshot() == before
    test.call(CLEAR_QUEUE)
    test.call(ADD, 0x101, 2, 3, 0xffffffff)
    test.call(TICK, expected_trace=[])

    for frame in [0, 1, 31998, 31999, 32000, 63999, 0xffffffff]:
        for delay in [0, 1, 2, 31999, 32000, 64000, 0xffffffff]:
            test.case(f"delayed frame arithmetic {frame}+{delay}", frame)
            test.handler(0, 1, 0)
            test.call(DELAY, 0x101, frame, delay, delay)
            test.call(TICK)
    test.case("wrap boundary can dispatch early", 31990)
    test.handler(0, 1, 0)
    test.call(DELAY, 0x101, 20, 0, 20)
    assert test.original.word(0x11c) == 10
    test.call(TICK, expected_trace=[(0, 0x101, 20, 0)])
    test.case("zero delay at final frame remains pending after wrap", 31999)
    test.handler(0, 1, 0)
    test.call(DELAY, 0x101, 0, 0, 0)
    test.call(TICK, expected_trace=[])
    assert test.original.word(0xf4) == 0
    test.case("queued zero frame becomes due after wrap", 31999)
    test.handler(0, 1, 0)
    test.call(DELAY, 0x101, 1, 2, 1)
    test.call(TICK, expected_trace=[(0, 0x101, 1, 2)])

    test.case("dispatch follows queue slot order", 10)
    test.handler(0, 1, 0)
    for slot, frame in enumerate([10, 0, 5, 11]):
        test.queue(slot, frame, 0x101, slot, frame)
    test.call(TICK, expected_trace=[(0, 0x101, i, frame)
                                    for i, frame in enumerate([10, 0, 5, 11])])

    test.case("callback disables a later handler")
    test.handler(0, 1, 0)
    test.handler(1, 1, 1)
    test.operation(0, 1, slot=1)
    test.call(POST, 0x101, 7, 8, expected_trace=[(0, 0x101, 7, 8)])
    test.case("callback changes a later mask")
    test.handler(0, 1, 0)
    test.handler(1, 0, 1)
    test.operation(0, 2, slot=1, value=1)
    test.call(POST, 0x101, 7, 8, expected_trace=[(0, 0x101, 7, 8), (1, 0x101, 7, 8)])
    test.case("native recursive event dispatch")
    test.handler(0, 3, 0)
    test.handler(1, 3, 1)
    test.operation(0, 4, event=0x201, argument1=3, argument2=4, target=POST)
    test.call(POST, 0x101, 1, 2, expected_trace=[(0, 0x101, 1, 2), (0, 0x201, 3, 4),
                                                (1, 0x201, 3, 4), (1, 0x101, 1, 2)])
    test.case("native attach during dispatch")
    test.handler(0, 1, 0)
    test.operation(0, 7, value=1, callback_argument=1, target=ATTACH)
    test.call(POST, 0x101, 1, 2, expected_trace=[(0, 0x101, 1, 2), (1, 0x101, 1, 2)])
    test.case("native reset during dispatch", 99)
    test.handler(0, 1, 0)
    test.handler(1, 1, 1)
    test.operation(0, 6, target=RESET_ALL)
    test.call(POST, 0x101, 1, 2, expected_trace=[(0, 0x101, 1, 2)])
    assert test.original.word(0) == 0

    test.case("callback changes the clock before a later queue slot")
    test.handler(0, 1, 0)
    test.queue(0, 1, 0x101, 0, 0)
    test.queue(1, 10, 0x101, 1, 0)
    test.operation(0, 3, value=10)
    test.call(TICK, expected_trace=[(0, 0x101, 0, 0), (0, 0x101, 1, 0)])
    test.case("native enqueue into a later slot dispatches in the same frame")
    test.handler(0, 1, 0)
    test.handler(1, 2, 1)
    test.queue(0, 1, 0x101, 0, 0)
    test.operation(0, 5, event=0x201, argument1=3, argument2=4, value=1, target=ADD)
    test.call(TICK, expected_trace=[(0, 0x101, 0, 0), (1, 0x201, 3, 4)])
    test.case("native enqueue into an already visited slot waits one frame")
    test.handler(0, 1, 0)
    test.handler(1, 2, 1)
    test.queue(0, 1, 0x201, 0, 0)
    test.queue(1, 1, 0x101, 1, 0)
    test.operation(0, 5, event=0x201, argument1=3, argument2=4, value=1, target=ADD)
    test.call(TICK, expected_trace=[(1, 0x201, 0, 0), (0, 0x101, 1, 0)])
    assert test.original.word(0xf4) == 0
    test.call(TICK, expected_trace=[(1, 0x201, 3, 4)])
    test.case("active queue slot remains occupied throughout callbacks")
    test.handler(0, 1, 0)
    test.queue(0, 1, 0x101)
    for i in range(1, 10):
        test.queue(i, 100, 0x201)
    test.operation(0, 5, event=0x201, value=1, target=ADD)
    test.call(TICK, expected_trace=[(0, 0x101, 0, 0)])
    assert test.original.word(0x120) == 0x101
    test.case("native clear queue during delayed dispatch")
    test.handler(0, 1, 0)
    test.queue(0, 1, 0x101)
    test.queue(1, 1, 0x101)
    test.operation(0, 6, target=CLEAR_QUEUE)
    test.call(TICK, expected_trace=[(0, 0x101, 0, 0)])
    test.case("native relative scheduling from a callback")
    test.handler(0, 1, 0)
    test.handler(1, 2, 1)
    test.operation(0, 5, event=0x201, argument1=2, argument2=3, value=2, target=DELAY)
    test.call(POST, 0x101, 0, 0, expected_trace=[(0, 0x101, 0, 0)])
    test.call(TICK, expected_trace=[])
    test.call(TICK, expected_trace=[(1, 0x201, 2, 3)])


def random_cases(test):
    chooser = random.Random(0x544a4556)
    modes = [ATTACH, POST, ADD, DELAY, TICK, TICK, TICK, RESET_CLOCK,
             RESET_HANDLERS, CLEAR_QUEUE, RESET_ALL]
    for case in range(500):
        test.case(f"stateful random sequence {case}", chooser.choice([0, 1, 31990, 31999]))
        for slot in range(20):
            test.handler(slot, chooser.choice([0, 1, 2, 3, 0xff, 0xffffffff]),
                         chooser.randrange(8), used=chooser.choice([0, 1, 0x80000000]))
        for _ in range(48):
            name = chooser.choice(modes)
            event = (chooser.choice([0, 1, 2, 3, 0xff, 0x800000, 0xffffff]) << 8) | chooser.randrange(256)
            a, b = chooser.getrandbits(32), chooser.getrandbits(32)
            if name == ATTACH:
                test.attach(chooser.choice([0, 1, 2, 3, 0xffffffff]), chooser.randrange(8))
            elif name == POST:
                test.call(name, event, a, b)
            elif name in (ADD, DELAY):
                frame = chooser.choice([0, 1, 2, 20, 31999, 32000, 64000, 0xffffffff])
                test.call(name, event, a, b, frame)
            else:
                test.call(name)


def main():
    default_zig, default_lld = load_default_tools()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--zig", type=Path, default=default_zig)
    parser.add_argument("--ld-lld", type=Path, default=default_lld)
    parser.add_argument("--native-exe", type=Path)
    parser.add_argument("--dol", type=Path, default=ROOT / "baserom.dol")
    parser.add_argument("--report", type=Path, default=ROOT / "build/research/events-verification.json")
    args = parser.parse_args()
    if not args.zig or not args.ld_lld:
        raise SystemExit("Zig and ld.lld paths are required (via --zig/--ld-lld or tools/local/research-config.json)")
    begin_report(args.report)
    dol = Dol(args.dol)
    # Allocation size, allocator call, and constructor call from the actual DOL.
    allocation = dol.read(0x8002946c, 12)
    if allocation != bytes.fromhex("386001bc4809dac94bfda02d"):
        raise AssertionError("Event-manager allocation evidence differs from expected build")
    elf, commands = compile_cpp(args.zig.resolve(strict=True), args.ld_lld.resolve(strict=True),
                                "event_candidates", [ROOT / "research/event_callback_fixture.cpp"])
    original, candidate = EventMachine(dol, elf, original=True), EventMachine(dol, elf)
    native = NativeEventMachine(args.native_exe, FUNCTIONS, original.callbacks) if args.native_exe else None
    test = Comparison(original, candidate, native)
    targeted_cases(test)
    random_cases(test)
    sources = ["research/event_candidates.cpp", "research/event_layout.h",
               "research/event_callback_fixture.cpp", "research/event_candidates.ld",
               "include/DUN_Events.h", "include/types.h", "tools/ppc_harness.py",
               "tools/verify_events.py", "tools/dol.py", "tools/native_pc.py"]
    report = {"status": "passed", "dol_sha1": dol.sha1,
              "source_sha256": {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in sources},
              "allocation_evidence": {"address": "0x8002946c", "bytes": allocation.hex(), "size": EXTENT},
              "zig_version": subprocess.check_output([str(args.zig.resolve()), "version"], text=True).strip(),
              "compile_commands": commands,
              "dependencies": {p: importlib.metadata.version(p) for p in ("unicorn", "pyelftools")},
              "cases": test.cases, "case_count": len(test.cases),
              "calls_compared": test.counts, "total_calls": sum(test.counts.values()),
              "callbacks_compared": test.callbacks,
              "native_windows": {"verified": bool(native), "calls": sum(test.counts.values()) if native else 0,
                                 "executable_sha256": native.process.sha256 if native else None},
              "comparison": "Persistent object state, surrounding 4-KiB region, callback order/arguments, fixture effects, constructor return",
              "limitation": "Finite behavioral testing under Unicorn; no original-compiler instruction matching or full game rebuild"}
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": "passed", "calls": report["total_calls"],
                      "callbacks": test.callbacks, "cases": len(test.cases),
                      "per_function": test.counts, "report": str(args.report)}, indent=2))


if __name__ == "__main__":
    main()
