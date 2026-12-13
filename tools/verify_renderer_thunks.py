"""Byte-check a reconstructed renderer thunk against the pristine DOL."""
import hashlib
import json
import os
from pathlib import Path
import subprocess

from dol import Dol
from elftools.elf.elffile import ELFFile
from ppc_harness import ROOT, PowerPCMachine, load_default_tools, STACK
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import UC_PPC_REG_1, UC_PPC_REG_3

NAME = "func_800BAE58"
ADDRESS = 0x800BAE58
SIZE = 32
NEW_NAME = "func_800B10A4"
NEW_ADDRESS = 0x800B10A4
NEW_SIZE = 44
FRAME_NAME = "func_800B9D1C"
FRAME_ADDRESS = 0x800B9D1C
FRAME_SIZE = 44
INIT_NAME = "func_800AEC20"
INIT_ADDRESS = 0x800AEC20
INIT_SIZE = 48
VIEWPORT_NAME = "PSR_StartViewport"
VIEWPORT_ADDRESS = 0x800B88DC
VIEWPORT_SIZE = 116
VSYNC_NAME = "PSR_VSync"
VSYNC_ADDRESS = 0x800B9C94
VSYNC_SIZE = 132
BEGIN_NAME = "PSR_BeginRenderList"
BEGIN_ADDRESS = 0x800B8B14
BEGIN_SIZE = 84
BLACK_NAME = "func_800B9B84"
BLACK_ADDRESS = 0x800B9B84
BLACK_FLAG = 0x801887B4
VI_SET_BLACK = 0x80098924
VI_FLUSH = 0x80098788
REPORT = ROOT / "build/research/renderer-thunks-verification.json"


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def build_candidate():
    zig, linker = load_default_tools()
    source = ROOT / "research/renderer_thunks_candidates.cpp"
    linker_script = ROOT / "research/renderer_thunk.ld"
    out = ROOT / "build/research"
    out.mkdir(parents=True, exist_ok=True)
    obj = out / "renderer_thunks_candidates.o"
    elf = out / "renderer_thunk.elf"
    env = os.environ.copy()
    for key, name in (("ZIG_GLOBAL_CACHE_DIR", "renderer-thunks-zig-global"),
                      ("ZIG_LOCAL_CACHE_DIR", "renderer-thunks-zig-local")):
        cache = ROOT / "build" / name
        cache.mkdir(parents=True, exist_ok=True)
        env[key] = str(cache)
    subprocess.run([
        str(zig), "c++", "-target", "powerpc-freestanding-none", "-O2",
        "-ffreestanding", "-fno-exceptions", "-fno-rtti", "-fno-stack-protector",
        "-ffp-contract=off", "-fno-vectorize", "-fno-slp-vectorize", "-fno-pic",
        "-ffunction-sections", "-nostdlib", "-I", str(ROOT), "-I", str(ROOT / "include"),
        "-c", str(source), "-o", str(obj),
    ], cwd=ROOT, env=env, check=True)
    subprocess.run([
        str(linker), "-m", "elf32ppc", "-T", str(linker_script), "--gc-sections",
        "-u", NAME, "-u", NEW_NAME, "-u", FRAME_NAME, "-u", INIT_NAME,
        "-u", VIEWPORT_NAME,
        "-u", VSYNC_NAME,
        "-u", BEGIN_NAME,
        "-u", BLACK_NAME,
        "--defsym=func_800BAAF8=0x800BAAF8",
        "--defsym=func_800B5AF4=0x800B5AF4",
        "--defsym=func_800BB914=0x800BB914",
        f"--defsym=VISetBlack=0x{VI_SET_BLACK:X}",
        f"--defsym=VIFlush=0x{VI_FLUSH:X}",
        str(obj), "-o", str(elf),
        "--defsym=func_800B9BD0=0x800B9BD0",
        "--defsym=PSR_FlipBuffers=0x800B9D18",
        "--defsym=func_800B9D48=0x800B9D48",
    ], cwd=ROOT, check=True)
    return elf


def read_function(elf_path, name):
    with elf_path.open("rb") as stream:
        image = ELFFile(stream)
        symbols = image.get_section_by_name(".symtab")
        symbol = next(item for item in symbols.iter_symbols() if item.name == name)
        address, size = symbol["st_value"], symbol["st_size"]
        for segment in image.iter_segments():
            if segment["p_type"] != "PT_LOAD":
                continue
            start, data = segment["p_vaddr"], segment.data()
            if start <= address and address + size <= start + len(data):
                offset = address - start
                return address, size, data[offset:offset + size]
    raise RuntimeError(f"could not extract {name} from candidate ELF")


def main():
    REPORT.write_text(json.dumps({"status": "not_verified"}, indent=2) + "\n")
    source = ROOT / "research/renderer_thunks_candidates.cpp"
    linker_script = ROOT / "research/renderer_thunk.ld"
    dol_path = ROOT / "baserom.dol"
    elf = build_candidate()
    bodies = {}
    for name, address, size in ((NAME, ADDRESS, SIZE),
                                (NEW_NAME, NEW_ADDRESS, NEW_SIZE),
                                (FRAME_NAME, FRAME_ADDRESS, FRAME_SIZE),
                                (INIT_NAME, INIT_ADDRESS, INIT_SIZE),
                                (VIEWPORT_NAME, VIEWPORT_ADDRESS, VIEWPORT_SIZE),
                                (VSYNC_NAME, VSYNC_ADDRESS, VSYNC_SIZE),
                                (BEGIN_NAME, BEGIN_ADDRESS, BEGIN_SIZE)):
        candidate_address, candidate_size, candidate = read_function(elf, name)
        original = Dol(dol_path).read(address, size)
        assert candidate_address == address, (name, hex(candidate_address))
        assert candidate_size == size, (name, candidate_size)
        assert candidate == original, {
            name: {"candidate": candidate.hex(), "original": original.hex()}}
        bodies[name] = candidate.hex()

    # Compare the readable C reconstruction against the original for both
    # branch outcomes, treating VI entry points as external hardware services.
    behavior_functions = {BLACK_NAME: (BLACK_ADDRESS, None)}
    behavior_machines = [PowerPCMachine(Dol(dol_path), behavior_functions),
                         PowerPCMachine(Dol(dol_path), behavior_functions)]
    candidate_address, candidate_size, candidate_black = read_function(elf, BLACK_NAME)
    assert candidate_address == BLACK_ADDRESS and candidate_size > 0
    behavior_machines[1].cpu.mem_write(BLACK_ADDRESS, candidate_black)
    traces = [[], []]
    for slot, machine in enumerate(behavior_machines):
        for target in (VI_SET_BLACK, VI_FLUSH):
            machine.cpu.mem_write(target, bytes.fromhex("4e800020"))

        def observe(cpu, pc, size, user_data, trace_slot=slot):
            if pc in (VI_SET_BLACK, VI_FLUSH):
                traces[trace_slot].append(pc)

        machine.cpu.hook_add(UC_HOOK_CODE, observe)

    behavior_cases = []
    for initial_flag in (0, 1, 0x12345678, 0xFFFFFFFF):
        for trace in traces:
            trace.clear()
        for machine in behavior_machines:
            machine.cpu.mem_write(BLACK_FLAG, initial_flag.to_bytes(4, "big"))
        behavior_machines[0].call(BLACK_NAME)
        behavior_machines[1].call(BLACK_NAME)
        observed = []
        for machine in behavior_machines:
            result = machine.cpu.reg_read(UC_PPC_REG_3)
            flag = int.from_bytes(machine.cpu.mem_read(BLACK_FLAG, 4), "big")
            stack = machine.cpu.reg_read(UC_PPC_REG_1)
            observed.append((result, flag, stack))
        expected_trace = [] if initial_flag == 0 else [VI_SET_BLACK, VI_FLUSH]
        assert observed[0] == observed[1], (initial_flag, observed)
        assert observed[0] == (0 if initial_flag == 0 else 1, 0, STACK), (initial_flag, observed)
        assert traces[0] == traces[1] == expected_trace, (initial_flag, traces, expected_trace)
        behavior_cases.append({"initial_flag": initial_flag,
                               "return": observed[0][0],
                               "final_flag": observed[0][1],
                               "calls": [hex(address) for address in traces[0]]})
    report = {
        "status": "passed",
        "dol_sha1": hashlib.sha1(dol_path.read_bytes()).hexdigest(),
        "source_sha256": {"baserom.dol": sha256(dol_path),
                           "research/renderer_thunks_candidates.cpp": sha256(source),
                           "research/renderer_thunk.ld": sha256(linker_script),
                           "tools/verify_renderer_thunks.py": sha256(Path(__file__)),
                           "tools/dol.py": sha256(ROOT / "tools/dol.py")},
        "elf_path": "build/research/renderer_thunk.elf",
        "elf_sha256": sha256(elf),
        "per_function": {NAME: 1, NEW_NAME: 1, FRAME_NAME: 1, INIT_NAME: 1, VIEWPORT_NAME: 1, VSYNC_NAME: 1, BEGIN_NAME: 1, BLACK_NAME: len(behavior_cases)},
        "per_function_addresses": {NAME: ADDRESS, NEW_NAME: NEW_ADDRESS,
                                    FRAME_NAME: FRAME_ADDRESS, INIT_NAME: INIT_ADDRESS,
                                    VIEWPORT_NAME: VIEWPORT_ADDRESS, VSYNC_NAME: VSYNC_ADDRESS,
                                    BEGIN_NAME: BEGIN_ADDRESS, BLACK_NAME: BLACK_ADDRESS},
        "compiled_body_hex": bodies,
        "behavioral_cases": {BLACK_NAME: behavior_cases},
        "scope": "six complete compiled PowerPC routines match pristine DOL bodies byte-for-byte; the readable C black-frame handler matches DOL return, global-state and VI-call behavior in four flag cases",
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({"status": report["status"],
                      "functions": [NAME, NEW_NAME, FRAME_NAME, INIT_NAME, VIEWPORT_NAME, VSYNC_NAME, BEGIN_NAME],
                      "sizes": [SIZE, NEW_SIZE, FRAME_SIZE, INIT_SIZE, VIEWPORT_SIZE, VSYNC_SIZE, BEGIN_SIZE],
                      "behavioral_cases": len(behavior_cases),
                      "report": str(REPORT)}, indent=2))


if __name__ == "__main__":
    main()
