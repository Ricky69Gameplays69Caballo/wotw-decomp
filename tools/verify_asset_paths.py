"""Compare the recovered filename routine with the original game and native PC code."""
import argparse
import hashlib
import importlib.metadata
import json
import random
import string
import subprocess
from pathlib import Path

from dol import Dol
from native_pc import NativeProcess
from ppc_harness import ROOT, PowerPCMachine, begin_report, compile_cpp, load_default_tools

FUNCTIONS = {"func_8000C1DC": (0x8000c1dc, None)}
OUTPUT, INPUT = 0x81202000, 0x81203000


def cases():
    yield from ["GFX\\SFX\\FONT.PS2", "gfx/fe/bg1.ps2", "GFX\\FE\\WARTITLE.BAD",
                "file.psd", "file.psh", "file.psk", "file.bad", "FILE.GMF", "FILE.GAD",
                "file.ps2.extra", "directory.ps2/file.ps2", ".ps2", "file.", ".",
                "FILE.PS22", "file.unknown", "file with spaces.PS2", "dir\\mixed\\file.psh"]
    # Every single printable ASCII byte in the name and every extension alias.
    for c in string.printable[:95]:
        for extension in ("ps2", "psd", "psh", "psk", "bad", "gmf", "other"):
            yield "a" + c + "b." + extension
    rng = random.Random(0x544a5043)
    alphabet = string.ascii_letters + string.digits + " _-./\\"
    for _ in range(1500):
        prefix = "".join(rng.choice(alphabet) for _ in range(rng.randint(1, 210)))
        extension = rng.choice(("ps2", "PsD", "PSH", "pSk", "bad", "gmf", "PS2.tmp", ""))
        yield prefix + "." + extension
    for length in (1, 2, 3, 4, 7, 15, 31, 63, 127, 251):
        yield "a" * length + ".ps2"


def main():
    default_zig, default_lld = load_default_tools()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--zig", type=Path, default=default_zig)
    parser.add_argument("--ld-lld", type=Path, default=default_lld)
    parser.add_argument("--native-exe", type=Path)
    parser.add_argument("--dol", type=Path, default=ROOT / "baserom.dol")
    parser.add_argument("--report", type=Path, default=ROOT / "build/research/asset-path-verification.json")
    args = parser.parse_args()
    if not args.zig or not args.ld_lld:
        raise SystemExit("Zig and ld.lld paths are required (via --zig/--ld-lld or tools/local/research-config.json)")
    begin_report(args.report)
    dol = Dol(args.dol)
    # Extension literals and replacement words from the actual executable.
    aliases = dol.read(0x800f0d7c, 44)
    if aliases != b".\0\0\0PS2\0GMF\0PSD\0GCD\0PSH\0GCH\0PSK\0GCK\0BAD\0GAD\0":
        raise AssertionError("Filename aliases differ from the target build")
    elf, commands = compile_cpp(args.zig.resolve(strict=True), args.ld_lld.resolve(strict=True),
                                "asset_path_candidates")
    machines = [PowerPCMachine(dol, FUNCTIONS), PowerPCMachine(dol, FUNCTIONS, elf)]
    native = NativeProcess(args.native_exe) if args.native_exe else None
    count, examples = 0, []
    try:
        for value in cases():
            encoded = value.encode("ascii") + b"\0"
            if len(encoded) > 256:
                raise AssertionError("Test input exceeds the original caller's 256-byte buffer")
            input_bytes = bytearray(b"\x5a" * 512)
            input_bytes[96:96 + len(encoded)] = encoded
            output_bytes = b"\xa5" * 1024
            states = []
            for machine in machines:
                machine.cpu.mem_write(INPUT, bytes(input_bytes))
                machine.cpu.mem_write(OUTPUT, output_bytes)
                machine.call("func_8000C1DC", INPUT + 96, OUTPUT + 128)
                states.append(bytes(machine.cpu.mem_read(OUTPUT, 1024)) + bytes(machine.cpu.mem_read(INPUT, 512)))
            if native:
                _, data, trace = native.request(5, length=len(encoded), payload=encoded)
                if trace:
                    raise AssertionError("Filename conversion produced event callbacks")
                states.append(data)
            if any(state != states[0] for state in states[1:]):
                raise AssertionError(f"Filename/output guard/source mismatch for {value!r}")
            if states[0][1024:] != bytes(input_bytes):
                raise AssertionError(f"Original filename routine modified its input: {value!r}")
            if count < 18:
                result = states[0][128:].split(b"\0", 1)[0].decode("ascii")
                examples.append({"input": value, "output": result})
            count += 1
    finally:
        if native:
            native.close()
    sources = ["research/asset_path_candidates.cpp", "research/asset_path_candidates.ld",
               "tools/verify_asset_paths.py", "tools/ppc_harness.py", "tools/native_pc.py", "tools/dol.py"]
    report = {"status": "passed", "dol_sha1": dol.sha1,
              "source_sha256": {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in sources},
              "calls_compared": {"func_8000C1DC": count}, "total_calls": count,
              "compile_commands": commands,
              "zig_version": subprocess.check_output([str(args.zig.resolve()), "version"], text=True).strip(),
              "dependencies": {p: importlib.metadata.version(p) for p in ("unicorn", "pyelftools")},
              "native_windows": {"verified": bool(native), "calls": count if native else 0,
                                 "executable_sha256": native.sha256 if native else None},
              "examples": examples,
              "comparison": "Complete output region with guards and complete unchanged input region",
              "limitation": "Finite behavioral checks on ASCII inputs with a period and non-overlapping buffers; no instruction matching"}
    args.report.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": "passed", "calls": count, "native_windows": bool(native),
                      "report": str(args.report)}, indent=2))


if __name__ == "__main__":
    main()
