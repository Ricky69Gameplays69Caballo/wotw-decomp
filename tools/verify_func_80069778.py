"""Byte-compare func_80069778 with the pristine GameCube DOL."""
import hashlib, json, os, subprocess
from pathlib import Path
from elftools.elf.elffile import ELFFile
from dol import Dol
from ppc_harness import ROOT, load_default_tools

NAME = "func_80069778"
ADDRESS = 0x80069778
REPORT = ROOT / "build/research/func-80069778-verification.json"
SOURCE = ROOT / "research/func_80069778_candidates.cpp"
LINKER_SCRIPT = ROOT / "research/func_80069778_candidate.ld"

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def main():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text('{"status":"not_verified"}\n', encoding="utf-8")
    zig, linker = load_default_tools()
    obj = ROOT / "build/research/func_80069778_candidate.o"
    elf_path = ROOT / "build/research/func_80069778_candidate.elf"
    env = os.environ.copy()
    for key, folder in (("ZIG_GLOBAL_CACHE_DIR", "func-80069778-zig-global"), ("ZIG_LOCAL_CACHE_DIR", "func-80069778-zig-local")):
        cache = ROOT / "build" / folder
        cache.mkdir(parents=True, exist_ok=True)
        env[key] = str(cache)
    cmd = [str(zig), "c++", "-target", "powerpc-freestanding-none", "-O2", "-ffreestanding", "-fno-exceptions", "-fno-rtti", "-fno-stack-protector", "-fno-pic", "-nostdlib", "-c", str(SOURCE), "-o", str(obj)]
    subprocess.run(cmd, cwd=ROOT, env=env, check=True)
    link = [str(linker), "-m", "elf32ppc", "-T", str(LINKER_SCRIPT), str(obj), "-o", str(elf_path)]
    subprocess.run(link, cwd=ROOT, check=True)
    with elf_path.open("rb") as stream:
        elf = ELFFile(stream)
        symbols = elf.get_section_by_name(".symtab")
        sym = next(s for s in symbols.iter_symbols() if s.name == NAME)
        start, size = sym["st_value"], sym["st_size"]
        body = None
        for segment in elf.iter_segments():
            if segment["p_type"] == "PT_LOAD" and segment["p_vaddr"] <= start and start + size <= segment["p_vaddr"] + len(segment.data()):
                body = segment.data()[start-segment["p_vaddr"]:start-start+size]
                break
    original = Dol(ROOT / "baserom.dol").read(ADDRESS, 4)
    if start != ADDRESS or size != 4 or body != original:
        raise RuntimeError(f"DOL mismatch: address={start:#x}, size={size}, candidate={body.hex() if body else None}, DOL={original.hex()}")
    report = {"status":"passed", "dol_sha1":hashlib.sha1((ROOT/"baserom.dol").read_bytes()).hexdigest(), "calls_compared":{NAME:1}, "per_function_addresses":{NAME:ADDRESS}, "elf_path":"build/research/func_80069778_candidate.elf", "elf_sha256":sha(elf_path), "source_sha256":{p:sha(ROOT/p) for p in ("baserom.dol", "research/func_80069778_candidates.cpp", "research/func_80069778_candidate.ld", "tools/verify_func_80069778.py")}, "scope":"Complete four-byte no-op leaf; the compiled PPC instruction at the original DOL address is byte-identical."}
    REPORT.write_text(json.dumps(report, indent=2)+"\n", encoding="utf-8")
    print(json.dumps({"status":"passed", "name":NAME, "address":hex(ADDRESS), "bytes":body.hex(), "report":str(REPORT)}, indent=2))

if __name__ == "__main__": main()
