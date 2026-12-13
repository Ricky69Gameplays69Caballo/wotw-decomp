"""Build and byte-check tiny PowerPC register helpers against the pristine DOL."""
import hashlib
import json
import os
import subprocess
from pathlib import Path

from dol import Dol
from ppc_harness import ROOT, load_default_tools
from elftools.elf.elffile import ELFFile

REPORT = ROOT / "build/research/short-asm-helpers-verification.json"
SOURCES = ("research/player_candidates.cpp", "research/os_register_candidates.cpp",
           "research/startup_wrapper_candidates.cpp", "research/audio_wrapper_candidates.cpp")
LINKER_SCRIPT = "research/player.ld"
WRAPPER_SOURCE = "research/engine_io_candidates.cpp"
WRAPPER_LINKER = "research/short_wrapper.ld"
FUNCTIONS = {
    "func_800808B4": 0x800808B4,
    "func_80085E14": 0x80085E14,
    "__OSUnlockSram": 0x8008CA34,
    "__OSUnlockSramEx": 0x8008CA58,
    "func_8008EB9C": 0x8008EB9C,
    "func_800ACD24": 0x800ACD24,
    "func_800AE230": 0x800AE230,
    "func_800B61C4": 0x800B61C4,
    "CHR_Main_LoadCharacterWithFunction": 0x800AF188,
    "CHR_CalculateCharacterJoints": 0x800B08EC,
    "func_800C7180": 0x800C7180,
    "func_800C71AC": 0x800C71AC,
    "func_80082D10": 0x80082D10,
    "SIRefreshSamplingRate": 0x800927EC,
    "APP_LoadTechnicalData__FPc": 0x8000FC68,
    "APP_LoadAndParseTechnicalData__FUc": 0x8000FFA0,
    "__init_user": 0x8008E8CC,
    "func_8008E940": 0x8008E940,
    "func_8008E960": 0x8008E960,
    "__shr2u": 0x8007FF4C,
    "func_8007FF50": 0x8007FF50,
    "func_8007FF54": 0x8007FF54,
    "__shr2i": 0x8007FF5C,
    "func_800871EC": 0x800871EC,
    "func_8008A390": 0x8008A390,
    "__DBExceptionDestination": 0x80092880,
    "__OSDBIntegrator": 0x80088DE0,
    "func_8008BA8C": 0x8008BA8C,
    "__OSDBJump": 0x80088E04,
    "func_80088414": 0x80088414,
    "func_8008841C": 0x8008841C,
    "func_80088424": 0x80088424,
    "func_8008842C": 0x8008842C,
    "func_80088434": 0x80088434,
    "func_8008843C": 0x8008843C,
    "PPCMfmsr": 0x800883C0,
    "PPCMtmsr": 0x800883C8,
    "PPCMfhid0": 0x800883D0,
    "PPCMthid0": 0x800883D8,
    "PPCMfl2cr": 0x800883E0,
    "PPCMtl2cr": 0x800883E8,
    "PPCMtdec": 0x800883F0,
    "PPCSync": 0x800883F8,
    "PPCMfhid2": 0x8008848C,
    "PPCMthid2": 0x80088494,
    "PPCMtwpar": 0x8008849C,
    "PPCSetFpNonIEEEMode": 0x800884CC,
    "OSGetStackPointer": 0x8008A558,
    "OSGetTick": 0x8008E860,
    "PPCHalt": 0x80088400,
    "func_80080894": 0x80080894,
    "func_80088444": 0x80088444,
    "func_80088464": 0x80088464,
}
EXPECTED_SIZES = {name: 8 for name in FUNCTIONS}
EXPECTED_SIZES["func_800808B4"] = 36
EXPECTED_SIZES["func_80085E14"] = 36
EXPECTED_SIZES["func_8008EB9C"] = 28
EXPECTED_SIZES["func_800ACD24"] = 28
EXPECTED_SIZES["__OSUnlockSram"] = 36
EXPECTED_SIZES["__OSUnlockSramEx"] = 36
EXPECTED_SIZES["func_800AE230"] = 32
EXPECTED_SIZES["func_800B61C4"] = 44
EXPECTED_SIZES["CHR_Main_LoadCharacterWithFunction"] = 36
EXPECTED_SIZES["CHR_CalculateCharacterJoints"] = 40
EXPECTED_SIZES["__init_user"] = 32
EXPECTED_SIZES["func_8008E940"] = 32
EXPECTED_SIZES["func_8008E960"] = 32
EXPECTED_SIZES.update({"__shr2u": 4, "func_8007FF50": 4,
                       "func_8007FF54": 8, "__shr2i": 12,
                       "func_800871EC": 8, "func_8008A390": 8,
                       "__DBExceptionDestination": 16,
                       "func_8008BA8C": 24,
                       "__OSDBJump": 4})
EXPECTED_SIZES["PPCHalt"] = 20
EXPECTED_SIZES["func_80080894"] = 32
EXPECTED_SIZES["func_80088444"] = 32
EXPECTED_SIZES["func_80088464"] = 40
EXPECTED_SIZES["__OSDBIntegrator"] = 36
EXPECTED_SIZES["func_800C7180"] = 44
EXPECTED_SIZES["func_800C71AC"] = 44
EXPECTED_SIZES["func_80082D10"] = 40
EXPECTED_SIZES["SIRefreshSamplingRate"] = 36
EXPECTED_SIZES["APP_LoadTechnicalData__FPc"] = 44
EXPECTED_SIZES["APP_LoadAndParseTechnicalData__FUc"] = 52


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def build_elf():
    zig, linker = load_default_tools()
    out = ROOT / "build/research"
    out.mkdir(parents=True, exist_ok=True)
    env = os.environ.copy()
    for key, name in (("ZIG_GLOBAL_CACHE_DIR", "short-asm-zig-global"),
                      ("ZIG_LOCAL_CACHE_DIR", "short-asm-zig-local")):
        cache = ROOT / "build" / name
        cache.mkdir(parents=True, exist_ok=True)
        env[key] = str(cache)
    objects = []
    for source_rel in SOURCES:
        source = ROOT / source_rel
        obj = out / (source.stem + "_short_asm.o")
        subprocess.run([
            str(zig), "c++", "-target", "powerpc-freestanding-none", "-O2",
            "-ffreestanding", "-fno-exceptions", "-fno-rtti", "-fno-stack-protector",
            "-ffp-contract=off", "-fno-vectorize", "-fno-slp-vectorize", "-fno-pic",
            "-ffunction-sections", "-nostdlib", "-I", str(ROOT), "-I", str(ROOT / "include"),
            "-c", str(source), "-o", str(obj),
        ], cwd=ROOT, env=env, check=True)
        objects.append(obj)
    elf = out / "short_asm_helpers.elf"
    command = [str(linker), "-m", "elf32ppc", "-T", str(ROOT / LINKER_SCRIPT),
               "--gc-sections", "--defsym=__init_cpp=0x8008E8EC"]
    for name in FUNCTIONS:
        command.extend(("-u", name))
    command.append("--defsym=SISetSamplingRate=0x80092708")
    command.extend((*map(str, objects), "-o", str(elf)))
    subprocess.run(command, cwd=ROOT, check=True)
    wrapper_source = ROOT / WRAPPER_SOURCE
    wrapper_obj = out / "engine_io_short_wrapper.o"
    subprocess.run([
        str(zig), "c++", "-target", "powerpc-freestanding-none", "-O2",
        "-ffreestanding", "-fno-exceptions", "-fno-rtti", "-fno-stack-protector",
        "-ffp-contract=off", "-fno-vectorize", "-fno-slp-vectorize", "-fno-pic",
        "-ffunction-sections", "-nostdlib", "-I", str(ROOT), "-I", str(ROOT / "include"),
        "-c", str(wrapper_source), "-o", str(wrapper_obj),
    ], cwd=ROOT, env=env, check=True)
    wrapper_elf = out / "short_wrapper.elf"
    subprocess.run([
        str(linker), "-m", "elf32ppc", "-T", str(ROOT / WRAPPER_LINKER),
        "--gc-sections", "-u", "func_800808B4", "-u", "func_80085E14", "-u", "func_800AE230", "-u", "func_800ACD24",
        "-u", "__OSUnlockSram", "-u", "__OSUnlockSramEx", "-u", "__init_user",
        "-u", "func_8008E940", "-u", "func_8008E960", "-u", "func_800B61C4",
        "-u", "CHR_Main_LoadCharacterWithFunction",
        "-u", "CHR_CalculateCharacterJoints",
        "-u", "APP_LoadTechnicalData__FPc", "-u", "APP_LoadAndParseTechnicalData__FUc",
        "-u", "func_800C7180", "-u", "func_800C71AC",
        "-u", "func_80082D10",
        "-u", "func_80082D38",
        "--defsym=func_800AE274=0x800AE274", "--defsym=__init_cpp=0x8008E8EC",
        "--defsym=__OSCurrHeap=0x802594E0", "--defsym=func_800897C8=0x800897C8",
        "--defsym=func_800AEE90=0x800AEE90",
        "--defsym=func_800AFD5C=0x800AFD5C",
        "--defsym=func_800C7110=0x800C7110",
        "--defsym=func_80082D38=0x80082D38",
        *map(str, objects), str(wrapper_obj), "-o", str(wrapper_elf),
    ], cwd=ROOT, check=True)
    return elf, wrapper_elf


def read_function(elf_path, name):
    with elf_path.open("rb") as stream:
        elf = ELFFile(stream)
        symbols = elf.get_section_by_name(".symtab")
        symbol = next((entry for entry in symbols.iter_symbols()
                       if entry.name == name and entry["st_value"]), None)
        if symbol is None:
            raise KeyError(f"{name} is missing from {elf_path}")
        address, size = symbol["st_value"], symbol["st_size"]
        for segment in elf.iter_segments():
            if segment["p_type"] != "PT_LOAD":
                continue
            start, data = segment["p_vaddr"], segment.data()
            if start <= address and address + size <= start + len(data):
                offset = address - start
                return address, size, data[offset:offset + size]
    raise ValueError(f"{name} is not in a loadable ELF segment")


def main():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(json.dumps({"status": "not_verified"}, indent=2) + "\n")
    elf, wrapper_elf = build_elf()
    dol = Dol(ROOT / "baserom.dol")
    matches = {}
    mismatches = []
    for name, address in FUNCTIONS.items():
        function_elf = wrapper_elf if name in ("func_800808B4", "func_80085E14", "func_800AE230", "func_800ACD24", "__OSUnlockSram", "__OSUnlockSramEx", "__init_user", "func_8008E940", "func_8008E960", "func_800B61C4", "CHR_Main_LoadCharacterWithFunction", "CHR_CalculateCharacterJoints", "func_800C7180", "func_800C71AC", "func_80082D10", "APP_LoadTechnicalData__FPc", "APP_LoadAndParseTechnicalData__FUc") else elf
        _candidate_address, size, candidate = read_function(function_elf, name)
        expected_size = EXPECTED_SIZES[name]
        original = dol.read(address, expected_size)
        if size != expected_size or candidate != original:
            mismatches.append({"name": name, "size": size,
                               "candidate_hex": candidate.hex(),
                               "original_hex": original.hex()})
        else:
            matches[name] = 1
    source_paths = [*SOURCES, WRAPPER_SOURCE, WRAPPER_LINKER, LINKER_SCRIPT, "baserom.dol",
                    "tools/verify_short_asm_helpers.py"]
    report = {
        "status": "passed" if not mismatches and len(matches) == len(FUNCTIONS) else "not_verified",
        "dol_sha1": hashlib.sha1((ROOT / "baserom.dol").read_bytes()).hexdigest(),
        "source_sha256": {path: sha256(ROOT / path) for path in source_paths},
        "elf_path": "build/research/short_asm_helpers.elf",
        "elf_sha256": sha256(elf),
        "wrapper_elf_path": "build/research/short_wrapper.elf",
        "wrapper_elf_sha256": sha256(wrapper_elf),
        "per_function": matches,
        "per_function_addresses": {name: FUNCTIONS[name] for name in matches},
        "mismatches": mismatches,
        "scope": "each compiled PPC helper body has its declared size and equals the same pristine DOL body byte-for-byte",
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({"status": report["status"], "matched": len(matches),
                      "mismatches": mismatches, "report": str(REPORT)}, indent=2))
    if report["status"] != "passed":
        raise RuntimeError("one or more short PPC helpers do not match the pristine DOL")


if __name__ == "__main__":
    main()
