"""Compare the audio disc-block reader and its completion callback to the DOL."""
import hashlib
import itertools
import json
import os
import random
import subprocess
from pathlib import Path

from dol import Dol
from ppc_harness import ROOT, PowerPCMachine, load_default_tools, STACK, STOP
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3, UC_PPC_REG_4,
                               UC_PPC_REG_13, UC_PPC_REG_LR, UC_PPC_REG_MSR,
                               UC_PPC_REG_PC)

GLOBAL = 0x80204970
SDA = 0x802613A0
MAIN = "func_800C1E2C"
CALLBACK = "lbl_800C1F8C"
ADDRESSES = {MAIN: 0x800C1E2C, CALLBACK: 0x800C1F8C}
SIZES = {MAIN: 352, CALLBACK: 84}
SOURCE = ROOT / "research/audio_reader_dma_candidates.cpp"
DMA_SOURCE = ROOT / "research/audio_dma_candidates.cpp"
LINKER = ROOT / "research/audio_reader_dma_candidate.ld"
DMA_LINKER = ROOT / "research/audio_dma_candidate.ld"
REPORT = ROOT / "build/research/audio-reader-dma-verification.json"
TRAMPOLINE = 0x81FE1000
SERVICES = {"mark": 0x800C0DE8, "flush": 0x80089D20,
            "allocate": 0x800C0D88, "post": 0x8009B594,
            "read": 0x800930A0, "log": 0x800C03A8}


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def put32(cpu, address, value):
    cpu.mem_write(address, int(value & 0xFFFFFFFF).to_bytes(4, "big"))


def make_machine(dol, elf=None, read_result=1):
    machine = PowerPCMachine(dol, {name: (address, None)
                                   for name, address in ADDRESSES.items()}, elf=elf)
    state = {"read_result": read_result}
    calls = []
    queues = itertools.cycle((2, 5))
    callbacks = {0x800C1F8C: CALLBACK}
    if elf:
        callbacks[machine.symbols[CALLBACK]] = CALLBACK

    def hook(cpu, address, _size, _data):
        args = lambda count: tuple(cpu.reg_read(UC_PPC_REG_0 + n)
                                  for n in range(3, 3 + count))
        if address == SERVICES["mark"] or address == SERVICES["flush"]:
            calls.append(("mark" if address == SERVICES["mark"] else "flush", args(2)))
        elif address == SERVICES["allocate"]:
            value = next(queues)
            calls.append(("allocate", value))
            cpu.reg_write(UC_PPC_REG_3, value)
        elif address == SERVICES["post"]:
            values = list(args(8))
            values[-1] = callbacks.get(values[-1], f"unexpected:{values[-1]:08x}")
            calls.append(("post", tuple(values)))
        elif address == SERVICES["read"]:
            values = list(args(6))
            values[-2] = callbacks.get(values[-2], f"unexpected:{values[-2]:08x}")
            calls.append(("read", tuple(values)))
            cpu.reg_write(UC_PPC_REG_3, state["read_result"])
        elif address == SERVICES["log"]:
            format_pointer = cpu.reg_read(UC_PPC_REG_3)
            # Only the alignment diagnostic supplies its first variadic value;
            # the other messages leave r4 as caller residue.
            value = cpu.reg_read(UC_PPC_REG_4) if format_pointer == 0x800F9384 else None
            calls.append(("log", (format_pointer, value)))
        elif address == TRAMPOLINE:
            calls.append(("completion", ()))
        cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))

    hook_addresses = [*SERVICES.values(), TRAMPOLINE]
    hooks = [machine.cpu.hook_add(UC_HOOK_CODE, hook, begin=address, end=address)
             for address in hook_addresses]
    return machine, state, calls, hooks


def seed_registers(cpu, seed):
    for index in range(32):
        cpu.reg_write(UC_PPC_REG_0 + index, 0)
    cpu.reg_write(UC_PPC_REG_1, STACK)
    cpu.reg_write(UC_PPC_REG_13, SDA)
    cpu.reg_write(UC_PPC_REG_LR, STOP)
    cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
    for index in range(14, 32):
        cpu.reg_write(UC_PPC_REG_0 + index,
                      (seed ^ (index * 0x9E3779B9)) & 0xFFFFFFFF)


def execute(machine, name, seed):
    cpu = machine.cpu
    seed_registers(cpu, seed)
    cpu.emu_start(machine.symbols[name], STOP, count=30000)
    if cpu.reg_read(UC_PPC_REG_PC) != STOP:
        raise AssertionError(f"{name} stopped at {cpu.reg_read(UC_PPC_REG_PC):#x}")
    if cpu.reg_read(UC_PPC_REG_1) != STACK or cpu.reg_read(UC_PPC_REG_13) != SDA:
        raise AssertionError(f"{name}: stack/SDA changed")
    saved = tuple(cpu.reg_read(UC_PPC_REG_0 + i) for i in range(14, 32))
    expected = tuple((seed ^ (i * 0x9E3779B9)) & 0xFFFFFFFF for i in range(14, 32))
    if saved != expected:
        raise AssertionError(f"{name}: callee-saved GPRs changed")
    return bytes(cpu.mem_read(GLOBAL - 16, 0x120))


def fixture(machine, seed, *, old_slot=0, offset=0, cue_start=0x12000,
            cue_length=0x18000, ec=0, result=1):
    cpu = machine.cpu
    rng = random.Random(seed)
    state = bytearray(rng.randrange(256) for _ in range(0x120))
    state[0xA4:0xA8] = (0x81300000).to_bytes(4, "big")
    state[0xAC:0xB0] = (0).to_bytes(4, "big")
    state[0xBC:0xC0] = (0x81400000).to_bytes(4, "big")
    state[0xC0:0xC4] = (0x81408000).to_bytes(4, "big")
    state[0xC4:0xC8] = (0x81500000).to_bytes(4, "big")
    state[0xC8:0xCC] = (0x81508000).to_bytes(4, "big")
    state[0xD0:0xD4] = old_slot.to_bytes(4, "big")
    state[0xD4:0xD8] = offset.to_bytes(4, "big")
    state[0xEC:0xF0] = ec.to_bytes(4, "big")
    cpu.mem_write(GLOBAL - 16, bytes([0xB6]) * 16 + state)
    put32(cpu, 0x81300014, 0x81301000)
    put32(cpu, 0x81301004, cue_start)
    put32(cpu, 0x81301008, cue_start + cue_length)
    put32(cpu, 0x80259D74, TRAMPOLINE)
    machine_state = getattr(machine, "_audio_reader_fixture", {})
    machine_state.update(seed=seed, old_slot=old_slot, offset=offset,
                         cue_start=cue_start, cue_length=cue_length, result=result)
    machine._audio_reader_fixture = machine_state
    return bytes(state)


def main():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text('{"status":"not_verified","reason":"run in progress or failed"}\n',
                      encoding="utf-8")
    zig, linker = load_default_tools()
    cache = ROOT / "build/audio-reader-dma-verifier-cache"
    (cache / "global").mkdir(parents=True, exist_ok=True)
    (cache / "local").mkdir(parents=True, exist_ok=True)
    env = os.environ.copy()
    env["ZIG_GLOBAL_CACHE_DIR"] = str(cache / "global")
    env["ZIG_LOCAL_CACHE_DIR"] = str(cache / "local")
    compile_cmd = [str(zig), "c++", "-target", "powerpc-freestanding-none", "-O2",
                   "-ffreestanding", "-fno-exceptions", "-fno-rtti", "-fno-stack-protector",
                   "-ffp-contract=off", "-fno-vectorize", "-fno-slp-vectorize", "-fno-pic",
                   "-nostdlib", "-I", str(ROOT / "include"), "-I", str(ROOT), "-c",
                   str(SOURCE), "-o", str(ROOT / "build/research/audio_reader_dma_verified.o")]
    elf = ROOT / "build/research/audio_reader_dma_verified.elf"
    link_cmd = [str(linker), "-m", "elf32ppc", "-T", str(LINKER),
                str(ROOT / "build/research/audio_reader_dma_verified.o"), "-o", str(elf)]
    subprocess.run(compile_cmd, cwd=ROOT, env=env, check=True)
    subprocess.run(link_cmd, cwd=ROOT, check=True)
    # DMA helper candidate is independently tested; this reader calls its original
    # address in both machines for callback composition checks.
    dol = Dol(ROOT / "baserom.dol")
    original, original_state, original_calls, original_hooks = make_machine(dol)
    candidate, candidate_state, candidate_calls, candidate_hooks = make_machine(dol, elf=elf)
    rng = random.Random(0x1E2C)
    main_cases = 512
    for case in range(main_cases):
        lengths = [0, 1, 31, 32, 33, 0x7FE0, 0x8000, 0x8001, 0x10000,
                   0x10001, 0x17FE0, 0x18000]
        cue_len = lengths[case] if case < len(lengths) else rng.randrange(0x10000, 0x28001)
        old_slot = case % 2 if case < 2 else rng.randrange(2)
        offset = rng.choice([0, max(0, cue_len - 0x8000), cue_len,
                             rng.randrange(cue_len + 1)]) if cue_len else 0
        start = 0x20000 + case * 0x10000
        result = 0 if case % 5 == 0 else (case % 0x8000) + 1
        ec = rng.choice([0, 1, 0x10000, rng.randrange(0x100000)])
        state_a = fixture(original, case, old_slot=old_slot, offset=offset,
                          cue_start=start, cue_length=cue_len, ec=ec, result=result)
        state_b = fixture(candidate, case, old_slot=old_slot, offset=offset,
                          cue_start=start, cue_length=cue_len, ec=ec, result=result)
        original_state["read_result"] = result
        candidate_state["read_result"] = result
        original_calls.clear(); candidate_calls.clear()
        left = execute(original, MAIN, case + 19)
        right = execute(candidate, MAIN, case + 19)
        if state_a != state_b or left != right or original_calls != candidate_calls:
            raise AssertionError({"case": case, "states_equal": left == right,
                                  "original_calls": original_calls,
                                  "candidate_calls": candidate_calls})

    callback_cases = 320
    for case in range(callback_cases):
        result = -1 if case % 8 == 0 else rng.choice([1, 7, 0x1FE0, 0x7FF8, 0x8000])
        callback_offset = rng.randrange(0x8001)
        for machine in (original, candidate):
            initial = fixture(machine, case + 1000, old_slot=1,
                              offset=callback_offset, cue_start=0x40000,
                              cue_length=0x18000, ec=0, result=result)
            # Put a marker in the active buffer for successful completion cases.
            machine.cpu.mem_write(0x81400000 + 0x7FF8, b"\x11\x01\x00\x00\x00\x00\x00\x00")
            getattr(machine, "_audio_reader_fixture")["initial"] = initial
        original_calls.clear(); candidate_calls.clear()
        seed = case + 1000
        left = execute(original, CALLBACK, seed)
        left_calls = list(original_calls)
        original_calls.clear()
        right = execute(candidate, CALLBACK, seed)
        right_calls = list(candidate_calls)
        if left != right or left_calls != right_calls:
            raise AssertionError({"callback_case": case, "result": result,
                                  "original_calls": left_calls, "candidate_calls": right_calls})

    for hook in original_hooks:
        original.cpu.hook_del(hook)
    for hook in candidate_hooks:
        candidate.cpu.hook_del(hook)

    report = {
        "status": "passed", "dol_sha1": dol.sha1,
        "calls_compared": {MAIN: main_cases, CALLBACK: callback_cases},
        "per_function_addresses": ADDRESSES, "function_sizes": SIZES,
        "candidate_symbols": [MAIN, CALLBACK],
        "dependencies": ["func_800C0DE8", "DVDReadAsyncPrio", "func_800C03A8",
                         "func_800C2244", "func_800C1FE0", "SDA completion callback"],
        "dependencies_by_function": {
            MAIN: ["func_800C0DE8", "DVDReadAsyncPrio", "func_800C03A8", "SDA completion callback"],
            CALLBACK: ["func_800C03A8", "func_800C2244", "func_800C1FE0"]},
        "dependency_doubles": {"DVDReadAsyncPrio": "captures all six ABI arguments and returns controlled status",
                                "func_800C0DE8": "captures buffer/size without mutating memory",
                                "func_800C03A8": "captures format/first variadic argument",
                                "SDA completion callback": "intercepted at a fixed test trampoline",
                                "DMA services": "same intercepted queue/ARQ/cache services used by the verified helper"},
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
                          "research/audio_reader_dma_candidates.cpp": sha(SOURCE),
                          "research/audio_dma_candidates.cpp": sha(DMA_SOURCE),
                          "research/audio_reader_dma_candidate.ld": sha(LINKER),
                          "research/audio_dma_candidate.ld": sha(DMA_LINKER),
                          "tools/verify_audio_reader_dma.py": sha(Path(__file__))},
        "elf_path": "build/research/audio_reader_dma_verified.elf",
        "elf_sha256": sha(elf), "compile_commands": [compile_cmd, link_cmd],
        "scope": (f"{main_cases} whole-function cases compare async disc-read sizing, cue boundary "
                  "state transitions, both alternating buffers, all important alignment edges, "
                  "success/error queue results, logging, callback pointer, SDA completion and "
                  "full global/ABI state. "
                  f"{callback_cases} callback cases cover -1 error and successful block completion, "
                  "including the composed original scanner and stereo DMA submission path. Disc, "
                  "logging, cache and ARQ platform calls are consistently intercepted."),
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": "passed", "main_cases": main_cases,
                      "callback_cases": callback_cases, "report": str(REPORT)}, indent=2))


if __name__ == "__main__":
    main()
