"""Differentially verify the stereo DMA splitter and its two ARQ callbacks."""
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
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3,
                               UC_PPC_REG_13, UC_PPC_REG_LR, UC_PPC_REG_MSR,
                               UC_PPC_REG_PC)

GLOBAL = 0x80204970
SDA = 0x802613A0
MAIN = "func_800C1FE0"
NOOP = "lbl_800C2134"
CALLBACK = "lbl_800C2138"
ADDRESSES = {MAIN: 0x800C1FE0, NOOP: 0x800C2134, CALLBACK: 0x800C2138}
SIZES = {MAIN: 340, NOOP: 4, CALLBACK: 116}
SOURCE = ROOT / "research/audio_dma_candidates.cpp"
LINKER = ROOT / "research/audio_dma_candidate.ld"
REPORT = ROOT / "build/research/audio-dma-verification.json"
DEPS = {"flush": 0x80089D20, "mark": 0x800C0DE8,
        "allocate": 0x800C0D88, "post": 0x8009B594}


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def put32(cpu, address, value):
    cpu.mem_write(address, int(value & 0xFFFFFFFF).to_bytes(4, "big"))


def setup(machine, state, seed):
    cpu = machine.cpu
    cpu.mem_write(GLOBAL - 16, bytes([0xD3]) * 16 + state)
    for index in range(32):
        cpu.reg_write(UC_PPC_REG_0 + index, 0)
    cpu.reg_write(UC_PPC_REG_1, STACK)
    cpu.reg_write(UC_PPC_REG_13, SDA)
    cpu.reg_write(UC_PPC_REG_LR, STOP)
    cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
    for index in range(14, 32):
        cpu.reg_write(UC_PPC_REG_0 + index,
                      (seed ^ (index * 0x9E3779B9)) & 0xFFFFFFFF)


def hooked_machine(dol, elf=None, ids=(3, 6)):
    machine = PowerPCMachine(dol, {name: (address, None)
                                   for name, address in ADDRESSES.items()}, elf=elf)
    calls = []
    queue_ids = itertools.cycle(ids)
    callback_names = {0x800C2134: NOOP, 0x800C2138: CALLBACK}
    if elf:
        callback_names = {machine.symbols[NOOP]: NOOP,
                          machine.symbols[CALLBACK]: CALLBACK}

    def dependency_hook(cpu, address, _size, _data):
        regs = lambda start, count: tuple(cpu.reg_read(UC_PPC_REG_0 + n)
                                         for n in range(start, start + count))
        if address == DEPS["flush"]:
            calls.append(("flush", regs(3, 2)))
        elif address == DEPS["mark"]:
            calls.append(("mark", regs(3, 2)))
        elif address == DEPS["allocate"]:
            value = next(queue_ids)
            calls.append(("allocate", value))
            cpu.reg_write(UC_PPC_REG_3, value)
        elif address == DEPS["post"]:
            args = list(regs(3, 8))
            callback = args[-1]
            if callback not in callback_names:
                raise AssertionError(f"unexpected ARQ callback pointer: {callback:#x}")
            args[-1] = callback_names[callback]
            calls.append(("post", tuple(args)))
        cpu.reg_write(UC_PPC_REG_PC, cpu.reg_read(UC_PPC_REG_LR))

    hooks = [machine.cpu.hook_add(UC_HOOK_CODE, dependency_hook,
                                  begin=address, end=address)
             for address in DEPS.values()]
    return machine, calls, hooks


def call(machine, name, seed):
    cpu = machine.cpu
    cpu.emu_start(machine.symbols[name], STOP, count=10000)
    if cpu.reg_read(UC_PPC_REG_PC) != STOP:
        raise AssertionError(f"{name} stopped at {cpu.reg_read(UC_PPC_REG_PC):#x}")
    if cpu.reg_read(UC_PPC_REG_1) != STACK or cpu.reg_read(UC_PPC_REG_13) != SDA:
        raise AssertionError(f"{name}: stack or SDA changed")
    saved = tuple(cpu.reg_read(UC_PPC_REG_0 + index) for index in range(14, 32))
    expected = tuple((seed ^ (index * 0x9E3779B9)) & 0xFFFFFFFF
                     for index in range(14, 32))
    if saved != expected:
        raise AssertionError(f"{name}: callee-saved registers changed")
    return bytes(cpu.mem_read(GLOBAL - 16, 0x120))


def callback_case(machine, name, channel, global_bytes, seed):
    cpu = machine.cpu
    cpu.mem_write(GLOBAL - 16, bytes([0xD3]) * 16 + global_bytes)
    request = 0x81320000
    cpu.mem_write(request, bytes(4) + channel.to_bytes(2, "big") + bytes(10))
    for index in range(32):
        cpu.reg_write(UC_PPC_REG_0 + index, 0)
    cpu.reg_write(UC_PPC_REG_1, STACK)
    cpu.reg_write(UC_PPC_REG_3, request)
    cpu.reg_write(UC_PPC_REG_13, SDA)
    cpu.reg_write(UC_PPC_REG_LR, STOP)
    cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
    for index in range(14, 32):
        cpu.reg_write(UC_PPC_REG_0 + index,
                      (seed ^ index * 0x10204081) & 0xFFFFFFFF)
    cpu.emu_start(machine.symbols[name], STOP, count=10000)
    if cpu.reg_read(UC_PPC_REG_PC) != STOP:
        raise AssertionError(f"{name} callback did not return")
    if cpu.reg_read(UC_PPC_REG_1) != STACK or cpu.reg_read(UC_PPC_REG_13) != SDA:
        raise AssertionError(f"{name} callback corrupted stack/SDA")
    regs = tuple(cpu.reg_read(UC_PPC_REG_0 + i) for i in range(14, 32))
    return bytes(cpu.mem_read(GLOBAL - 16, 0x120)), regs


def main():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text('{"status":"not_verified","reason":"run in progress or failed"}\n',
                      encoding="utf-8")
    zig, linker = load_default_tools()
    obj = ROOT / "build/research/audio_dma_verified.o"
    elf = ROOT / "build/research/audio_dma_verified.elf"
    cache = ROOT / "build/audio-dma-verifier-cache"
    (cache / "global").mkdir(parents=True, exist_ok=True)
    (cache / "local").mkdir(parents=True, exist_ok=True)
    env = os.environ.copy()
    env["ZIG_GLOBAL_CACHE_DIR"] = str(cache / "global")
    env["ZIG_LOCAL_CACHE_DIR"] = str(cache / "local")
    compile_command = [str(zig), "c++", "-target", "powerpc-freestanding-none", "-O2",
                       "-ffreestanding", "-fno-exceptions", "-fno-rtti", "-fno-stack-protector",
                       "-ffp-contract=off", "-fno-vectorize", "-fno-slp-vectorize", "-fno-pic",
                       "-nostdlib", "-I", str(ROOT / "include"), "-I", str(ROOT), "-c",
                       str(SOURCE), "-o", str(obj)]
    link_command = [str(linker), "-m", "elf32ppc", "-T", str(LINKER), str(obj), "-o", str(elf)]
    subprocess.run(compile_command, cwd=ROOT, env=env, check=True)
    subprocess.run(link_command, cwd=ROOT, check=True)
    dol = Dol(ROOT / "baserom.dol")
    original, original_calls, orig_hooks = hooked_machine(dol)
    candidate, candidate_calls, cand_hooks = hooked_machine(
        dol, elf=elf, ids=(3, 6))
    rng = random.Random(0xC1FE0)
    main_cases = 640
    sizes = [0, 1, 2, 31, 32, 33, 63, 64, 65, 0x5FE0, 0x5FF0,
             0x7F60, 0x7FF8, 0x8000, 0xFFFF, 0xFFFFFFFF]
    for case in range(main_cases):
        state = bytes(rng.randrange(256) for _ in range(0x120))
        state = bytearray(state)
        data_size = sizes[case] if case < len(sizes) else rng.getrandbits(32)
        selector = case % 2 if case < 16 else rng.getrandbits(32)
        state[0x2A:0x2C] = rng.randrange(0x10000).to_bytes(2, "big")
        state[0xBC:0xC0] = (0x81300000 + case * 0x10000).to_bytes(4, "big")
        state[0xC0:0xC4] = (0x81308000 + case * 0x10000).to_bytes(4, "big")
        state[0xC4:0xC8] = (0x81400000 + case * 0x10000).to_bytes(4, "big")
        state[0xC8:0xCC] = (0x81408000 + case * 0x10000).to_bytes(4, "big")
        state[0xD0:0xD4] = selector.to_bytes(4, "big")
        state[0xE4:0xE8] = data_size.to_bytes(4, "big")
        original_calls.clear(); candidate_calls.clear()
        setup(original, bytes(state), case * 13 + 7)
        original_state = call(original, MAIN, case * 13 + 7)
        setup(candidate, bytes(state), case * 13 + 7)
        candidate_state = call(candidate, MAIN, case * 13 + 7)
        if original_state != candidate_state or original_calls != candidate_calls:
            raise AssertionError({"case": case, "state_equal": original_state == candidate_state,
                                  "original_calls": original_calls,
                                  "candidate_calls": candidate_calls})

    for hook in orig_hooks:
        original.cpu.hook_del(hook)
    for hook in cand_hooks:
        candidate.cpu.hook_del(hook)

    rng = random.Random(0x2138)
    callback_cases = 512
    for case in range(callback_cases):
        channel = case % 2 if case < 2 else rng.randrange(2)
        initial = bytes(rng.randrange(256) for _ in range(0x120))
        # Exercise both sides of the callback's state-dependent C21AC condition.
        if case < 4:
            state = bytearray(initial)
            state[0x1C:0x20] = (0 if case & 1 else 1).to_bytes(4, "big")
            state[0xEC:0xF0] = (0 if case & 2 else 0xFFFFFFFF).to_bytes(4, "big")
            initial = bytes(state)
        seed = rng.getrandbits(32)
        left = callback_case(original, CALLBACK, channel, initial, seed)
        right = callback_case(candidate, CALLBACK, channel, initial, seed)
        if left != right:
            raise AssertionError({"callback_case": case, "channel": channel})

    # The 4-byte no-op callback is also required to compile to the exact original body.
    no_op_original = dol.read(ADDRESSES[NOOP], SIZES[NOOP])
    candidate_noop = candidate.cpu.mem_read(candidate.symbols[NOOP], SIZES[NOOP])
    if bytes(candidate_noop) != no_op_original:
        raise AssertionError("the 4-byte ARQ no-op callback is not an instruction match")

    report = {
        "status": "passed", "dol_sha1": dol.sha1,
        "calls_compared": {MAIN: main_cases, CALLBACK: callback_cases, NOOP: 1},
        "per_function_addresses": ADDRESSES,
        "function_sizes": SIZES,
        "candidate_symbols": list(ADDRESSES),
        "dependencies": ["DCFlushRange", "func_800C0DE8", "func_800C0D88",
                         "ARQPostRequest", "func_800C21AC"],
        "dependencies_by_function": {
            MAIN: ["DCFlushRange", "func_800C0DE8", "func_800C0D88", "ARQPostRequest"],
            NOOP: [], CALLBACK: ["func_800C21AC"]},
        "dependency_doubles": {"DCFlushRange": "captured pointer/size; no cache effect",
                                "func_800C0DE8": "captured pointer/size; no effect",
                                "func_800C0D88": "returns deterministic queue indices 3 and 6",
                                "ARQPostRequest": "captures all eight ABI arguments"},
        "source_sha256": {"baserom.dol": sha(ROOT / "baserom.dol"),
                          "research/audio_dma_candidates.cpp": sha(SOURCE),
                          "research/audio_dma_candidate.ld": sha(LINKER),
                          "tools/verify_audio_dma.py": sha(Path(__file__))},
        "elf_path": "build/research/audio_dma_verified.elf",
        "elf_sha256": sha(elf), "compile_commands": [compile_command, link_command],
        "scope": (f"{main_cases} full DMA-submission DOL comparisons cover alternating source/" 
                  "destination slots, zero through maximal and aligned/unaligned byte counts, "
                  "and randomized states. Both transfer call traces, callback identities, "
                  "global bytes, stack/SDA and callee-saved registers are compared. "
                  f"{callback_cases} whole-callback comparisons cover both channels and the "
                  "C21AC transition/sentinel condition. The no-op callback's four bytes are "
                  "compared directly with the DOL. Service and queue operations are intercepted; "
                  "original C21AC logic executes unchanged in both machines."),
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": "passed", "main_cases": main_cases,
                      "callback_cases": callback_cases, "report": str(REPORT)}, indent=2))


if __name__ == "__main__":
    main()
