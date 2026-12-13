"""Compile and byte-compare the C reconstruction of func_800C7790."""
import hashlib
import json
import os
import subprocess
from pathlib import Path
from elftools.elf.elffile import ELFFile
from dol import Dol

ROOT = Path(__file__).resolve().parents[1]
NAME, ADDRESS, SIZE = "func_800C7790", 0x800C7790, 44

def main():
    cfg = json.loads((ROOT / "tools/local/research-config.json").read_text())
    zig, linker = Path(cfg["zig"]), Path(cfg["ld_lld"])
    out = ROOT / "build/research"
    out.mkdir(parents=True, exist_ok=True)
    env = os.environ.copy()
    env["ZIG_GLOBAL_CACHE_DIR"] = str(ROOT / "build/c7790-global")
    env["ZIG_LOCAL_CACHE_DIR"] = str(ROOT / "build/c7790-local")
    src = ROOT / "research/func_800C7790_candidates.cpp"
    obj, elf = out / "func_800C7790.o", out / "func_800C7790.elf"
    subprocess.run([str(zig), "c++", "-target", "powerpc-freestanding-none", "-O2",
        "-ffreestanding", "-fno-exceptions", "-fno-rtti", "-fno-stack-protector",
        "-ffunction-sections", "-nostdlib", "-I", str(ROOT), "-I", str(ROOT / "include"),
        "-c", str(src), "-o", str(obj)], cwd=ROOT, env=env, check=True)
    subprocess.run([str(linker), "-m", "elf32ppc", "-T", str(ROOT / "research/func_800C7790.ld"),
        "--gc-sections", "-u", NAME, "--defsym=func_800C7750=0x800C7750", str(obj), "-o", str(elf)],
        cwd=ROOT, check=True)
    with ELFFile(open(elf, "rb")) as image:
        sym = image.get_section_by_name(".symtab").get_symbol_by_name(NAME)[0]
        sec = image.get_section(sym["st_shndx"])
        offset = sym["st_value"] - sec["sh_addr"]
        actual = sec.data()[offset:offset + SIZE]
    dol = Dol(ROOT / "baserom.dol")
    expected = dol.read(ADDRESS, SIZE)
    if actual != expected:
        mismatch = next((i for i, (a, b) in enumerate(zip(actual, expected)) if a != b), min(len(actual), len(expected)))
        print("actual:  ", actual.hex(" "))
        print("expected:", expected.hex(" "))
        raise SystemExit(f"FAIL: body differs at +0x{mismatch:X}")
    report = {"status": "passed", "dol_sha1": dol.sha1, "name": NAME,
        "address": f"0x{ADDRESS:08X}", "size": SIZE, "elf_path": "build/research/func_800C7790.elf",
        "elf_sha256": hashlib.sha256(elf.read_bytes()).hexdigest(),
        "calls_compared": {NAME: 1}, "per_function_addresses": {NAME: ADDRESS},
        "source_sha256": {"research/func_800C7790_candidates.cpp": hashlib.sha256(src.read_bytes()).hexdigest()},
        "compiled_sha256": hashlib.sha256(actual).hexdigest(), "comparison": "full linked function body byte-for-byte"}
    (out / "func-800C7790-verification.json").write_text(json.dumps(report, indent=2) + "\n")
    print(f"PASS: {NAME} {SIZE} bytes match pristine DOL exactly")

if __name__ == "__main__":
    main()
