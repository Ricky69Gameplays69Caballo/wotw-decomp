"""Verify the tiny fixed-status return routine byte-for-byte and by execution."""
import hashlib
import json
import os
import subprocess
from elftools.elf.elffile import ELFFile

from dol import Dol
from ppc_harness import ROOT, PowerPCMachine, load_default_tools

NAME, ADDRESS = "func_80028070", 0x80028070
REPORT = ROOT / "build/research/round-transition-status-verification.json"


def sha256(path): return hashlib.sha256(path.read_bytes()).hexdigest()


def build():
    zig, linker = load_default_tools()
    out = ROOT / "build/research"
    out.mkdir(parents=True, exist_ok=True)
    env = os.environ.copy()
    for key, value in (("ZIG_GLOBAL_CACHE_DIR", "round-status-zig-global"),
                       ("ZIG_LOCAL_CACHE_DIR", "round-status-zig-local")):
        cache = ROOT / "build" / value
        cache.mkdir(parents=True, exist_ok=True)
        env[key] = str(cache)
    source = ROOT / "research/round_transition_status_candidates.cpp"
    obj, elf = out / "round_transition_status.o", out / "round_transition_status.elf"
    subprocess.run([str(zig), "c++", "-target", "powerpc-freestanding-none", "-O2",
                    "-ffreestanding", "-fno-exceptions", "-fno-rtti",
                    "-fno-stack-protector", "-fno-pic", "-ffunction-sections",
                    "-nostdlib", "-c", str(source), "-o", str(obj)],
                   cwd=ROOT, env=env, check=True)
    subprocess.run([str(linker), "-m", "elf32ppc", "-T",
                    str(ROOT / "research/round_transition_status.ld"),
                    "--gc-sections", "-u", NAME, str(obj), "-o", str(elf)],
                   cwd=ROOT, check=True)
    with elf.open("rb") as stream:
        image = ELFFile(stream)
        sym = next(s for s in image.get_section_by_name(".symtab").iter_symbols()
                   if s.name == NAME)
        address, size = sym["st_value"], sym["st_size"]
        segment = next(seg for seg in image.iter_segments()
                       if seg["p_type"] == "PT_LOAD" and
                       seg["p_vaddr"] <= address < seg["p_vaddr"] + seg["p_filesz"])
        code = segment.data()[address - segment["p_vaddr"]:address - segment["p_vaddr"] + size]
    return elf, address, size, code


def main():
    elf, candidate_address, candidate_size, candidate_code = build()
    dol = Dol(ROOT / "baserom.dol")
    original_code = dol.read(ADDRESS, 8)
    if candidate_size != 8 or candidate_code != original_code:
        raise AssertionError({"candidate_size": candidate_size,
                              "candidate_code": candidate_code.hex(),
                              "original_code": original_code.hex()})
    functions = {NAME: (ADDRESS, "gpr")}
    results = []
    for candidate in (False, True):
        machine = PowerPCMachine(dol, functions,
            **({"elf": elf, "use_original_symbols": False} if candidate else {}))
        results.append(machine.call(NAME))
    if results != [13, 13]:
        raise AssertionError({"returns": results})
    paths = ("baserom.dol", "asm/text_0x8001009c.s",
             "research/round_transition_status_candidates.cpp",
             "research/round_transition_status.ld", "tools/verify_round_transition_status.py",
             "tools/ppc_harness.py", "tools/dol.py")
    report = {"status": "passed", "dol_sha1": dol.sha1,
              "source_sha256": {p: sha256(ROOT / p) for p in paths},
              "elf_path": "build/research/round_transition_status.elf",
              "elf_sha256": sha256(elf), "per_function": {NAME: 1},
              "per_function_addresses": {NAME: ADDRESS},
              "cases": [{"return": 13, "candidate_size": candidate_size,
                         "original_bytes": original_code.hex(),
                         "candidate_link_address": candidate_address}],
              "scope": "The function is exactly eight bytes; the compiled candidate matches the pristine DOL byte-for-byte and both original and candidate execute to return 13."}
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({"status": "passed", "function": NAME,
                      "bytes": candidate_size, "return": results[0],
                      "report": str(REPORT)}, indent=2))


if __name__ == "__main__": main()
