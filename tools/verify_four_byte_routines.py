"""Byte-compare tiny source-backed leaf routines with the pristine DOL."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess

from dol import Dol
from ppc_harness import ROOT, load_default_tools
from elftools.elf.elffile import ELFFile
from build_player_verification import build_player_verification

REPORT = ROOT / "build/research/four-byte-routines-verification.json"
MODULES = {
    "research/player_candidates.cpp": "player",
    "research/environment_candidates.cpp": "player",
    "research/math_float_bits_candidates.cpp": "math",
}
LINKERS = {"player": "research/player.ld", "math": "research/engine.ld"}


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_elf_function(path, name):
    with path.open("rb") as stream:
        elf = ELFFile(stream)
        symbols = elf.get_section_by_name(".symtab")
        symbol = next((item for item in symbols.iter_symbols()
                       if item.name == name and item["st_value"]), None)
        if symbol is None:
            raise KeyError(f"{name} is absent from {path}")
        address, size = symbol["st_value"], symbol["st_size"]
        for segment in elf.iter_segments():
            if segment["p_type"] != "PT_LOAD":
                continue
            start = segment["p_vaddr"]
            data = segment.data()
            if start <= address and address + size <= start + len(data):
                offset = address - start
                return address, size, data[offset:offset + size]
    raise ValueError(f"{name} at {address:#x} is not in a loadable ELF segment")


def build_math_elf():
    zig, linker = load_default_tools()
    source = ROOT / "research/math_float_bits_candidates.cpp"
    out = ROOT / "build/research"
    obj = out / "math_float_bits_candidates.o"
    elf = out / "math_float_bits_candidates.elf"
    env = os.environ.copy()
    for key, dirname in (("ZIG_GLOBAL_CACHE_DIR", "four-byte-zig-global-cache"),
                         ("ZIG_LOCAL_CACHE_DIR", "four-byte-zig-local-cache")):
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
    subprocess.run([
        str(linker), "-m", "elf32ppc", "-T", str(ROOT / LINKERS["math"]),
        str(obj), "-o", str(elf),
    ], cwd=ROOT, check=True)
    return elf


def main():
    REPORT.write_text(json.dumps({"status": "not_verified"}, indent=2) + "\n")
    inventory = json.loads((ROOT / "research/FULL_GAME_PROGRESS.json").read_text())
    candidates = [row for row in inventory["functions"]
                  if row.get("size") == 4
                  and row.get("candidate_location") in MODULES]
    if not candidates:
        raise RuntimeError("No unverified four-byte routines found")

    build_player_verification()
    out = ROOT / "build/research"
    player_elf = out / "four_byte_player_candidates.elf"
    shutil.copy2(out / "player_candidates.elf", player_elf)
    math_elf = build_math_elf()
    module_elfs = {"player": player_elf, "math": math_elf}
    dol = Dol(ROOT / "baserom.dol")
    matches, mismatches, elf_hashes = {}, [], {}

    for module, elf in module_elfs.items():
        elf_hashes[f"build/research/{elf.name}"] = sha256(elf)

    for row in candidates:
        name = row["name"]
        module = MODULES[row["candidate_location"]]
        address, candidate_size, candidate_bytes = read_elf_function(module_elfs[module], name)
        if candidate_size != 4:
            mismatches.append({"name": name, "reason": "compiled candidate is not four bytes",
                               "candidate_size": candidate_size})
            continue
        original = dol.read(row["address"], 4)
        if candidate_bytes != original:
            mismatches.append({"name": name, "reason": "candidate instruction differs",
                               "candidate_address": f"0x{address:08X}",
                               "candidate_hex": candidate_bytes.hex(), "original_hex": original.hex()})
            continue
        matches[name] = 1

    source_paths = sorted({row["candidate_location"] for row in candidates})
    source_paths.extend(("tools/verify_four_byte_routines.py", *sorted(set(LINKERS.values())),
                         "baserom.dol"))
    report = {
        "status": "passed" if matches else "not_verified",
        "dol_sha1": hashlib.sha1((ROOT / "baserom.dol").read_bytes()).hexdigest(),
        "source_sha256": {path: sha256(ROOT / path) for path in source_paths},
        "elf_sha256_by_path": elf_hashes,
        "per_function": matches,
        "per_function_addresses": {row["name"]: row["address"] for row in candidates
                                   if row["name"] in matches},
        "mismatches": mismatches,
        "scope": "exact four-byte compiled PPC function body compared with the same pristine DOL instruction bytes",
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({"status": report["status"], "matched": len(matches),
                      "mismatches": mismatches, "report": str(REPORT)}, indent=2))
    if not matches:
        raise RuntimeError("No candidate matched the exact four-byte DOL body; no progress credit awarded")


if __name__ == "__main__":
    main()
