"""Compare PPCDisableSpeculation's HID0 helper-call sequence against the DOL."""
import hashlib
import json
import os
from pathlib import Path
import subprocess

from build_player_verification import build_player_verification
from dol import Dol
from ppc_harness import ROOT, PowerPCMachine, load_default_tools
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import UC_PPC_REG_3

FUNCTIONS = {
    "PPCDisableSpeculation": (0x800884A4, None),
    "PPCMfhid0": (0x800883D0, "gpr"),
    "PPCMthid0": (0x800883D8, None),
}
HELPERS = {"PPCMfhid0": 0x800883D0, "PPCMthid0": 0x800883D8}
REPORT = ROOT / "build/research/ppc-disable-speculation-verification.json"


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def build_candidate():
    build_player_verification()
    zig, linker = load_default_tools()
    out = ROOT / "build/research"
    source = ROOT / "research/os_register_candidates.cpp"
    obj = out / "os_register_candidates_speculation.o"
    elf = out / "player_os_candidates.elf"
    env = os.environ.copy()
    for key, dirname in (("ZIG_GLOBAL_CACHE_DIR", "speculation-zig-global"),
                         ("ZIG_LOCAL_CACHE_DIR", "speculation-zig-local")):
        cache = ROOT / "build" / dirname
        cache.mkdir(parents=True, exist_ok=True)
        env[key] = str(cache)
    subprocess.run([
        str(zig), "c++", "-target", "powerpc-freestanding-none", "-O2",
        "-ffreestanding", "-fno-exceptions", "-fno-rtti", "-fno-stack-protector",
        "-ffp-contract=off", "-fno-vectorize", "-fno-slp-vectorize", "-fno-pic",
        "-nostdlib", "-I", str(ROOT), "-I", str(ROOT / "include"),
        "-c", str(source), "-o", str(obj),
    ], cwd=ROOT, env=env, check=True)
    objects = [out / "player_candidates.o", out / "environment_candidates.o",
               out / "environment_batch08_candidates.o", obj]
    objects = [path for path in objects if path.exists()]
    subprocess.run([str(linker), "-m", "elf32ppc", "-T", str(ROOT / "research/player.ld"),
                    "--unresolved-symbols=ignore-all",
                    *map(str, objects), "-o", str(elf)], cwd=ROOT, check=True)
    return elf, obj


def main():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(json.dumps({"status": "not_verified"}, indent=2) + "\n")
    elf, obj = build_candidate()
    dol_path = ROOT / "baserom.dol"
    dol = Dol(dol_path)
    original = PowerPCMachine(dol, FUNCTIONS)
    candidate = PowerPCMachine(dol, FUNCTIONS, elf=elf)
    traces = [[], []]
    machines = [original, candidate]
    helper_addresses = [
        {name: address for name, address in HELPERS.items()},
        {name: candidate.symbols[name] for name in HELPERS},
    ]
    for index, machine in enumerate(machines):
        reverse = {address: name for name, address in helper_addresses[index].items()}
        for address in reverse:
            machine.cpu.mem_write(address, bytes.fromhex("4e800020"))

        def on_call(cpu, address, size, user_data, events=traces[index], names=reverse):
            name = names.get(address)
            if name:
                events.append((name, cpu.reg_read(UC_PPC_REG_3)))

        machine.cpu.hook_add(UC_HOOK_CODE, on_call)
    for machine in machines:
        machine.call("PPCDisableSpeculation")
    expected = [("PPCMfhid0", 0), ("PPCMthid0", 0x200)]
    assert traces == [expected, expected], traces
    report = {
        "status": "passed",
        "dol_sha1": hashlib.sha1(dol_path.read_bytes()).hexdigest(),
        "source_sha256": {
            "baserom.dol": sha256(dol_path),
            "research/os_register_candidates.cpp": sha256(ROOT / "research/os_register_candidates.cpp"),
            "research/player_candidates.cpp": sha256(ROOT / "research/player_candidates.cpp"),
            "research/environment_candidates.cpp": sha256(ROOT / "research/environment_candidates.cpp"),
            "research/environment_batch08_candidates.cpp": sha256(ROOT / "research/environment_batch08_candidates.cpp"),
            "research/player.ld": sha256(ROOT / "research/player.ld"),
            "tools/build_player_verification.py": sha256(ROOT / "tools/build_player_verification.py"),
            "tools/ppc_harness.py": sha256(ROOT / "tools/ppc_harness.py"),
            "tools/dol.py": sha256(ROOT / "tools/dol.py"),
            "tools/verify_ppc_disable_speculation.py": sha256(Path(__file__)),
        },
        "elf_path": "build/research/player_os_candidates.elf",
        "elf_sha256": sha256(elf),
        "per_function": {"PPCDisableSpeculation": 1},
        "per_function_addresses": {"PPCDisableSpeculation": FUNCTIONS["PPCDisableSpeculation"][0]},
        "helper_trace": [{"function": name, "r3": value} for name, value in expected],
        "scope": "pristine DOL and compiled candidate call the already-verified HID0 reader then writer exactly once; the mocked reader returns zero and writer receives bit 9 set",
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
