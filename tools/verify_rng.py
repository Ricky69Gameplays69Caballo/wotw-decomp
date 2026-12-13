"""Compile C++ candidates and compare them with the actual game instructions."""
import argparse
import hashlib
import importlib.metadata
import json
import random
import struct
import subprocess
from pathlib import Path

from dol import Dol
from ppc_harness import ROOT, PowerPCMachine, compile_cpp, begin_report, load_default_tools
from native_pc import NativeRngMachine

STATE, INDEX = 0x80192480, 0x800FB5C0
FUNCTIONS = {
    "DUN_sgenrand__FUi": (0x80004980, None),
    "func_800049D4": (0x800049d4, "gpr"),
    "DUN_frand__Fv": (0x80004b70, "fpr"),
    "func_80004BBC": (0x80004bbc, "gpr"),
    "func_80004BE0": (0x80004be0, "fpr"),
    "DUN_RandomNumber__Fii": (0x80004c18, "gpr"),
}


class Machine(PowerPCMachine):
    def __init__(self, dol, elf=None):
        super().__init__(dol, FUNCTIONS, elf)

    def snapshot(self):
        return bytes(self.cpu.mem_read(STATE, 624 * 4)), bytes(self.cpu.mem_read(INDEX, 4))

    def restore(self, snapshot):
        self.cpu.mem_write(STATE, snapshot[0])
        self.cpu.mem_write(INDEX, snapshot[1])

    def guards(self):
        return (bytes(self.cpu.mem_read(STATE - 16, 16)),
                bytes(self.cpu.mem_read(STATE + 624 * 4, 16)),
                bytes(self.cpu.mem_read(INDEX - 16, 16)),
                bytes(self.cpu.mem_read(INDEX + 4, 16)))


def main():
    default_zig, default_lld = load_default_tools()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--zig", type=Path, default=default_zig)
    parser.add_argument("--ld-lld", type=Path, default=default_lld)
    parser.add_argument("--native-exe", type=Path)
    parser.add_argument("--dol", type=Path, default=ROOT / "baserom.dol")
    parser.add_argument("--report", type=Path, default=ROOT / "build/research/rng-verification.json")
    args = parser.parse_args()
    if not args.zig or not args.ld_lld:
        raise SystemExit("Zig and ld.lld paths are required (via --zig/--ld-lld or tools/local/research-config.json)")
    begin_report(args.report)
    dol = Dol(args.dol)
    elf, command = compile_cpp(args.zig.resolve(strict=True), args.ld_lld.resolve(strict=True), "rng_candidates")
    original, candidate = Machine(dol), Machine(dol, elf)
    native = NativeRngMachine(args.native_exe, FUNCTIONS) if args.native_exe else None
    counts = {name: 0 for name in FUNCTIONS}

    def compare(name, *arguments):
        before = original.snapshot()
        candidate.restore(before)
        if native:
            native.restore(before)
        expected = original.call(name, *arguments)
        actual = candidate.call(name, *arguments)
        # Seed's r3 is unspecified: only its complete state and index matter.
        if name != "DUN_sgenrand__FUi" and actual != expected:
            raise AssertionError(f"{name}{arguments}: result {actual!r}, expected {expected!r}")
        if candidate.snapshot() != original.snapshot():
            raise AssertionError(f"{name}{arguments}: RNG state/index mismatch")
        if candidate.guards() != original.guards():
            raise AssertionError(f"{name}{arguments}: neighboring memory changed")
        if native:
            native_result = native.call(name, *arguments)
            if native_result != expected or native.snapshot() != original.snapshot():
                raise AssertionError(f"{name}{arguments}: native Windows result/state differs")
        counts[name] += 1
        return expected

    # Exercise the image's unseeded sentinel and automatic default seed.
    default_prefix = [compare("func_800049D4") for _ in range(16)]
    seeds = [0, 1, 4357, 5489, 0x7fffffff, 0x80000000, 0xffffffff]
    seeds += [random.Random(0x544A + i).getrandbits(32) for i in range(16)]
    ranges = [(0, 0), (0, 1), (-10, 10), (20, 30), (30, 20),
              (-100, -50), (-50, -100), (0, 32767), (0, 16777216),
              (0, 16777217), (0, 2147483647), (-2147483648, 2147483647),
              (2147483647, -2147483648), (-2147483648, -2147483648),
              (2147483647, 2147483647), (-1, 0), (0, -1),
              (0, -2147483648), (-2147483648, 0)]
    for seed in seeds:
        compare("DUN_sgenrand__FUi", seed)
        # More than three state refills; check full state after every draw.
        for _ in range(1900):
            compare("func_800049D4")
        for _ in range(64):
            compare("DUN_frand__Fv")
            compare("func_80004BBC")
            compare("func_80004BE0")
        for first, second in ranges:
            for _ in range(8):
                compare("DUN_RandomNumber__Fii", first, second)
    # Non-seeded state patterns catch errors hidden by the normal seed recurrence.
    chooser = random.Random(0x544a5757)
    for index in [0, 1, 226, 227, 396, 397, 622, 623, 624, 625]:
        state = struct.pack(">624I", *(chooser.getrandbits(32) for _ in range(624)))
        baseline = (state, struct.pack(">I", index))
        for name in FUNCTIONS:
            if name == "DUN_sgenrand__FUi":
                continue
            original.restore(baseline)
            arguments = (-10, 10) if name == "DUN_RandomNumber__Fii" else ()
            compare(name, *arguments)
    compare("DUN_sgenrand__FUi", 4357)
    for _ in range(5000):
        name = chooser.choice(list(FUNCTIONS)[1:])
        arguments = chooser.choice(ranges) if name == "DUN_RandomNumber__Fii" else ()
        compare(name, *arguments)
    report = {"status": "passed", "dol_sha1": dol.sha1,
              "candidate_sha256": hashlib.sha256((ROOT / "research/rng_candidates.cpp").read_bytes()).hexdigest(),
              "source_sha256": {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in
                                ["research/rng_candidates.cpp", "research/rng_candidates.ld", "include/types.h",
                                 "tools/ppc_harness.py", "tools/verify_rng.py", "tools/dol.py", "tools/native_pc.py"]},
              "native_windows": {"verified": bool(native), "calls": sum(counts.values()) if native else 0,
                                 "executable_sha256": native.process.sha256 if native else None},
              "zig_version": subprocess.check_output([str(args.zig.resolve()), "version"], text=True).strip(),
              "compile_command": command, "seeds": seeds,
              "dependencies": {name: importlib.metadata.version(name) for name in ("unicorn", "pyelftools")},
              "calls_compared": counts, "total_calls": sum(counts.values()),
              "default_seed_prefix": default_prefix,
              "comparison": "Return-register bits, all 624 state words, index, and neighboring-memory guards after every call",
              "limitation": "Behavioral checks under Unicorn; no original-compiler instruction matching or full game rebuild"}
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": report["status"], "calls": report["total_calls"],
                      "per_function": counts, "report": str(args.report)}, indent=2))


if __name__ == "__main__":
    main()
