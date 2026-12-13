"""Pristine-DOL differential verification of renderer / core engine candidates.

Unlike the gameplay harness, this never replaces original renderer code with
return stubs. Scratch registers, FPSCR exception flags and private stack spill
bytes are intentionally not compared; ABI-preserved registers, defined returns,
all non-stack write footprints/final bytes and ordered MMIO accesses are.
"""
import hashlib
import itertools
import json
import os
from pathlib import Path
import random
import struct
import subprocess
import sys

from dol import Dol
from engine_paired_memory import PairedMemory, self_test as paired_memory_self_test
from ppc_harness import PowerPCMachine, ROOT, STOP, STACK, begin_report, load_default_tools
from unicorn import UC_HOOK_CODE, UC_HOOK_MEM_READ, UC_HOOK_MEM_WRITE
from unicorn.ppc_const import (
    UC_PPC_REG_0, UC_PPC_REG_FPR0, UC_PPC_REG_LR, UC_PPC_REG_MSR,
    UC_PPC_REG_PC, UC_PPC_REG_CR, UC_PPC_REG_CTR, UC_PPC_REG_XER,
    UC_PPC_REG_FPSCR,
)

REPORT = ROOT / "build/research/engine-verification.json"
BASE = 0x81600000
RETURN_KINDS = {
    "func_800B9AF8": "gpr",
    "func_800B2870": "gpr",
    "func_800B28C8": "gpr",
    "func_800B6E08": "gpr",
    "TIME_GetElapsedGameTime__Fv": "gpr",
    "CHR_ReturnNumberOfFrames": "gpr",

    "GXGetYScaleFactor": "fpr",
    "__OSSetExceptionHandler": "gpr",
    "__OSGetExceptionHandler": "gpr",
    "__OSGetDIConfig": "gpr",
    "OSSetCurrentHeap": "gpr",
    "OSGetCurrentContext": "gpr",
    "__OSSetInterruptHandler": "gpr",
    "__OSGetInterruptHandler": "gpr",
    "OSGetCurrentThread": "gpr",
    "OSDisableScheduler": "gpr",
    "SIIsChanBusy": "gpr",
    "func_80091544": "gpr",
    "SIGetStatus": "gpr",
    "SISetXY": "gpr",
    "SIEnablePolling": "gpr",
    "SIDisablePolling": "gpr",
    "func_800CA6A4": None,
    "func_800CA774": None,
    "func_800CA14C": None,
    "func_800CA200": None,
    "func_800CA300": None,
    "func_800CA5B0": None,
    "func_800CA508": None,
    "func_800CA0D8": None,
    "DSPCancelTask": "gpr",
    "func_800D0B48": "gpr",
    "DSPAddTask": "gpr",
    "AIGetDSPSampleRate": "gpr",
    "func_800B1AA8": "gpr",

    "GXSetDispCopyYScale": "gpr",
    "OSDisableInterrupts": "gpr",
    "OSEnableInterrupts": "gpr",
    "OSRestoreInterrupts": "gpr",
    "OSGetConsoleType": "gpr",
    "OSGetArenaLo": "gpr",
    "OSGetArenaHi": "gpr",
    "DSPCheckMailToDSP": "gpr",
    "func_800D0990": "gpr",
    "DSPReadMailFromDSP": "gpr",

    "func_800B9F20": "gpr", "func_800B9DFC": "gpr",
    "func_800B27B0": "gpr",
    "func_800B27D0": "gpr",
    "func_800B9F2C": "gpr",
    "func_800B65EC": "gpr",
    "func_800B3F34": "gpr",
    "func_800B3F48": "gpr",
    "func_800B4B68": "gpr",
    "func_800B82E4": "gpr",
    "func_800B82F8": "gpr",
    "func_800B8518": "gpr",
    "func_800B3F28": "fpr",
    "func_800B6A90": "gpr", "func_800B6A98": "gpr",
    "GXGetGPFifo": "gpr", "GXReadDrawSync": "gpr",
    "func_800B4B74": "fpr", "CHR_ReturnSkinnedJointPosition": "gpr",
    "func_800B425C": "gpr", "func_800B42A4": "gpr",
    "CHR_ReturnAnimWithID": "gpr", "func_800B7F84": "gpr",
    "func_800AD818": "gpr",
    "func_800AD870": "gpr", "func_800B272C": "gpr",
    "func_800B4800": "fpr", "func_800B74BC": "fpr", "func_800BAE78": "gpr",
    "func_800AF478": "gpr", "func_800B2808": "gpr",
    "GXGetTexBufferSize": "gpr",
    "GXSetTexRegionCallback": "gpr", "GXSetTlutRegionCallback": "gpr",
    "GXGetTexObjFmt": "gpr", "GXGetTexObjMipMap": "gpr",
    "PSR_ReturnIndependentShaderFromID": "gpr",
}


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def registries():
    return sorted((ROOT / "research").glob("engine_batch_*.json"))


def rows():
    result = [row for path in registries() for row in json.loads(path.read_text())]
    if len({r["name"] for r in result}) != len(result):
        raise ValueError("Duplicate engine function registry")
    if len({r["address"] for r in result}) != len(result):
        raise ValueError("Duplicate original engine address")
    return result


def compile_engine():
    zig, linker = load_default_tools()
    env = os.environ.copy()
    for key, directory in (("ZIG_GLOBAL_CACHE_DIR", "engine-zig-global-cache"),
                           ("ZIG_LOCAL_CACHE_DIR", "engine-zig-local-cache")):
        path = ROOT / "build" / directory
        path.mkdir(parents=True, exist_ok=True)
        env[key] = str(path)
    obj = ROOT / "build/research/engine_candidates.o"
    elf = obj.with_suffix(".elf")
    commands = [
        [str(zig), "c++", "-target", "powerpc-freestanding-none", "-O2",
         "-ffreestanding", "-fno-exceptions", "-fno-rtti", "-fno-stack-protector",
         "-ffp-contract=off", "-fno-vectorize", "-fno-slp-vectorize", "-fno-pic",
         "-nostdlib", "-I", str(ROOT), "-I", str(ROOT / "include"),
         "-c", str(ROOT / "research/engine_candidates.cpp"), "-o", str(obj)],
        [str(linker), "-m", "elf32ppc", "-T", str(ROOT / "research/engine.ld"),
         str(obj), "-o", str(elf)],
    ]
    for command in commands:
        subprocess.run(command, cwd=ROOT, env=env, check=True)
    return elf, commands, {
        "zig": subprocess.check_output([str(zig), "version"], text=True).strip(),
        "linker": subprocess.check_output([str(linker), "--version"], text=True).strip(),
    }


class EngineMachine(PowerPCMachine):
    def __init__(self, dol, functions, elf=None):
        super().__init__(dol, functions, elf)
        self.cpu.mem_map(0xCC000000, 0x10000)
        self.writes = set()
        self.mmio = []
        self.callbacks = []
        self.active = False
        self.initial_msr = 0x2000
        self.paired_memory = PairedMemory(self, dol)
        self.cpu.hook_add(UC_HOOK_MEM_WRITE, self.on_write)
        self.cpu.hook_add(UC_HOOK_MEM_READ, self.on_read, begin=0xCC000000, end=0xCC00FFFF)
        for address in (0x800A8F64, 0x800A9060):
            # Observe real original callbacks. Do not replace their instructions.
            self.cpu.hook_add(UC_HOOK_CODE, self.on_callback, begin=address, end=address)

    def on_callback(self, cpu, address, size, user):
        if self.active:
            count = 2 if address == 0x800A8F64 else 1
            self.callbacks.append([address, *[cpu.reg_read(UC_PPC_REG_0 + 3 + i) for i in range(count)]])

    def on_read(self, cpu, access, address, size, value, user):
        if self.active:
            self.mmio.append(["read", address, size,
                              int.from_bytes(cpu.mem_read(address, size), "big")])

    def on_write(self, cpu, access, address, size, value, user):
        if not self.active:
            return
        if 0xCC000000 <= address < 0xCC010000:
            self.mmio.append(["write", address, size, value & ((1 << (size * 8)) - 1)])
        # This ABI reserves the callee stack below r1 and caller LR slot at +4.
        if not (STACK - 0x10000 <= address and address + size <= STACK + 8):
            self.writes.update(range(address, address + size))

    def invoke(self, name, args, floats):
        cpu = self.cpu
        for i in range(32):
            cpu.reg_write(UC_PPC_REG_0 + i, (0xA5A50000 + i * 0x101) & 0xFFFFFFFF)
            cpu.reg_write(UC_PPC_REG_FPR0 + i,
                          struct.unpack(">Q", struct.pack(">d", i + 0.125))[0])
        cpu.reg_write(UC_PPC_REG_0 + 1, STACK)
        cpu.reg_write(UC_PPC_REG_0 + 2, 0x802713A0)
        cpu.reg_write(UC_PPC_REG_0 + 13, 0x802613A0)
        cpu.reg_write(UC_PPC_REG_LR, STOP)
        cpu.reg_write(UC_PPC_REG_MSR, self.initial_msr)
        for reg in (UC_PPC_REG_CR, UC_PPC_REG_CTR, UC_PPC_REG_XER, UC_PPC_REG_FPSCR):
            cpu.reg_write(reg, 0)
        for i, value in enumerate(args):
            if i < 8:
                cpu.reg_write(UC_PPC_REG_0 + 3 + i, value & 0xFFFFFFFF)
            else:
                cpu.mem_write(STACK + 8 + (i - 8) * 4, struct.pack(">I", value & 0xFFFFFFFF))
        for i, value in enumerate(floats):
            # Callers supply f32 promoted to the FPR's native 64-bit encoding.
            value = struct.unpack(">f", struct.pack(">f", value))[0]
            if i < 8:
                cpu.reg_write(UC_PPC_REG_FPR0 + 1 + i,
                              struct.unpack(">Q", struct.pack(">d", value))[0])
            else:
                cpu.mem_write(STACK + 8 + (i - 8) * 4, struct.pack(">f", value))
        preserved = [UC_PPC_REG_0 + i for i in [1, 2, 13, *range(14, 32)]]
        preserved += [UC_PPC_REG_FPR0 + i for i in range(14, 32)]
        before = [cpu.reg_read(r) for r in preserved]
        self.paired_memory.reset()
        self.writes.clear()
        self.mmio.clear()
        self.callbacks.clear()
        self.active = True
        try:
            cpu.emu_start(self.symbols[name], STOP, count=2000000)
        finally:
            self.active = False
        if cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise AssertionError(f"{name}: did not return within instruction budget")
        if [cpu.reg_read(r) for r in preserved] != before:
            raise AssertionError(f"{name}: ABI-preserved register changed")
        if cpu.reg_read(UC_PPC_REG_CR) & 0x00FFF000:
            raise AssertionError(f"{name}: ABI-preserved CR field changed")
        kind = self.functions[name][1]
        if kind == "gpr":
            return cpu.reg_read(UC_PPC_REG_0 + 3)
        if kind == "fpr":
            # Defined single-precision return; compare the actual f32 bits.
            value = struct.unpack(">d", struct.pack(">Q", cpu.reg_read(UC_PPC_REG_FPR0 + 1)))[0]
            return struct.pack(">f", value).hex()
        return None


class Harness:
    def __init__(self, dol, elf, registry):
        functions = {r["name"]: (r["address"], RETURN_KINDS.get(r["name"])) for r in registry}
        self.original = EngineMachine(dol, functions)
        self.candidate = EngineMachine(dol, functions, elf)
        self.calls = {name: 0 for name in functions}
        self.paired_counts = {name: 0 for name in functions}
        self.rng = random.Random(0x454E47494E45)
        self.label = ""

    def put(self, address, data):
        for machine in (self.original, self.candidate):
            machine.cpu.mem_write(address, data)

    def u32(self, address, *values):
        self.put(address, struct.pack(">" + "I" * len(values), *[v & 0xFFFFFFFF for v in values]))

    def u16(self, address, *values):
        self.put(address, struct.pack(">" + "H" * len(values), *values))

    def fixture(self, size=8192):
        self.put(BASE, self.rng.randbytes(size))

    def check(self, name, *args, floats=(), label=""):
        self.label = f"{name} / {label} / case {self.calls[name]}"
        try:
            expected = self.original.invoke(name, args, floats)
            actual = self.candidate.invoke(name, args, floats)
            if expected != actual:
                raise AssertionError(f"return: original={expected}, candidate={actual}")
            if self.original.cpu.reg_read(UC_PPC_REG_MSR) != self.candidate.cpu.reg_read(UC_PPC_REG_MSR):
                raise AssertionError("MSR effect differs")
            if self.original.mmio != self.candidate.mmio:
                raise AssertionError(f"MMIO access trace: {self.original.mmio} != {self.candidate.mmio}")
            if self.original.callbacks != self.candidate.callbacks:
                raise AssertionError(f"Original callback arguments/order: {self.original.callbacks} != {self.candidate.callbacks}")
            if self.original.writes != self.candidate.writes:
                diff = sorted(self.original.writes ^ self.candidate.writes)
                raise AssertionError(f"non-stack write footprint differs: {[hex(x) for x in diff[:16]]}")
            addresses = sorted(self.original.writes)
            for _, group in itertools.groupby(enumerate(addresses), lambda item: item[1] - item[0]):
                block = [item[1] for item in group]
                start, size = block[0], len(block)
                a = bytes(self.original.cpu.mem_read(start, size))
                b = bytes(self.candidate.cpu.mem_read(start, size))
                if a != b:
                    raise AssertionError(f"RAM at {start:#x}: {a.hex()} != {b.hex()}")
        except Exception as error:
            raise AssertionError(f"{self.label}: {error}") from error
        self.calls[name] += 1
        self.paired_counts[name] += self.original.paired_memory.count


def test_batch_01(h):
    rng = h.rng
    for _ in range(40):
        h.put(0x801F7910, rng.randbytes(64))
        h.check("func_800B4018")
    for flag in (0, 1, 0x80000000, 0xFFFFFFFF):
        h.u32(0x801886C4, flag)
        for value in (0.0, -0.0, 0.5, 1.0, -1.0, 10000.125, -999.75,
                      *[rng.uniform(-100, 100) for _ in range(100)]):
            h.check("func_800B4B74", floats=(value,), label=f"flag={flag:#x}")
    for count in (0, 1, 2, 7, 15, 16, 17, 31, 32, 63, 64, 255, 65535,
                  0xDEAD0005, *[rng.getrandbits(32) for _ in range(30)]):
        h.fixture()
        h.check("PSR_SetNumberOfLightsStatic", BASE + 128, count, label=f"count={count:#x}")
    for pi, dsp in itertools.product((0, 1, 0x80000000), repeat=2):
        for initial in (0, 0xFFFFFFFF, 0x12345678, rng.getrandbits(32)):
            h.u32(0xCC003000, initial)
            h.u32(0xCC006828, initial ^ 0xF0F0F0F0)
            h.check("func_800ABDAC", pi, dsp)
    for joint in range(12):
        for offset in (0, 4, -4, 8, 256):
            h.fixture()
            table = BASE + 512
            h.u32(BASE + 0x34, table)
            source = table + joint * 0x38 + 4
            h.u32(source, rng.getrandbits(32), 0x80000000, 0x7FC12345)
            h.check("CHR_ReturnSkinnedJointPosition", source + offset, BASE, 0xBAD, joint,
                    label=f"joint={joint}, overlap={offset}")
    h.fixture()
    h.u32(BASE + 0x34, 0)
    h.check("CHR_ReturnSkinnedJointPosition", BASE + 256, BASE, 0, 0xFFFFFFFF, label="no joints")
    for count in (-0x80000000, -1, 0, 1, 2, 31, 128, 1024, 4096):
        h.fixture(16384)
        h.check("func_800B26E8", BASE + 128, count)
        h.check("func_800B26E8", BASE + 128, count, label="involution")
    for function in ("func_800B425C", "func_800B42A4"):
        h.check(function, 0xFFFFFFFF, 0, label="null shader")
        h.fixture()
        h.u32(BASE + 0x20, 0)
        h.check(function, 999, BASE, label="null textures")
        for exponent in range(256):
            h.fixture()
            index, mapped = rng.randrange(8), rng.randrange(8)
            h.u32(BASE + 0x10, BASE + 128)
            h.u32(BASE + 0x20, BASE + 256)
            h.u32(BASE + 128 + index * 8 + 4, mapped)
            h.u32(BASE + 256 + mapped * 12, BASE + 512)
            h.put(BASE + 512 + 0x24, bytes((exponent, exponent)))
            h.check(function, index, BASE, label=f"exponent={exponent}")
    for count in (0, 1, 2, 32, 257, 32769):
        h.fixture(max(8192, 1024 + count * 16))
        table = BASE + 1024
        h.u16(BASE + 0x32, count)
        h.u32(BASE + 0x38, table)
        h.put(table, b"\x00\x01" + bytes(14) if count == 0 else (b"\x00\x01" + bytes(14)) * count)
        if count:
            h.u16(table + (count - 1) * 16, 65535)
        for id_value in (-1, -32768, 0, 1, 65535, 65536):
            h.check("CHR_ReturnAnimWithID", BASE, id_value, label=f"count={count}, id={id_value}")
    # Rotation with root/left-child/right-child nodes and optional middle subtree.
    for relation, middle in itertools.product(range(3), (False, True)):
        h.fixture()
        node, right, parent, between, root = [BASE + v for v in (128, 256, 384, 512, 640)]
        h.u32(node, 0, parent, 0, right)
        h.u32(right, 1, node, between if middle else 0, 0)
        h.u32(parent, 0, 0, node if relation == 1 else 0, node if relation == 2 else 0)
        h.u32(between, 0, right, 0, 0)
        h.u32(root, node if relation == 0 else parent)
        h.check("func_800AD5F0", node, root, label=f"relation={relation}, middle={middle}")
    for flags in itertools.product((0, 1, 0xFFFFFFFF), repeat=3):
        for address, flag in zip((0x801887E0, 0x801887E8, 0x801887F0), flags):
            h.u32(address, flag)
        h.check("func_800B7F84")
    for source_offset in (-4, 0, 4, 8, 12, 16, 60, 64, 256):
        for _ in range(10):
            h.fixture()
            output = BASE + 512
            h.check("func_800B1B00", output + source_offset, output, rng.getrandbits(32),
                    label=f"source offset={source_offset}")
    # Valid STL header sentinel + balanced tree, plus skewed trees.
    for shape in ("balanced", "left", "right", "single"):
        count = 1 if shape == "single" else 31
        h.fixture()
        header = BASE + 128
        nodes = [BASE + 256 + i * 32 for i in range(count)]
        def build(indices, parent):
            if not indices:
                return 0
            pivot = len(indices) // 2 if shape == "balanced" else (len(indices) - 1 if shape == "left" else 0)
            i = indices[pivot]
            left = build(indices[:pivot], nodes[i])
            right = build(indices[pivot + 1:], nodes[i])
            h.u32(nodes[i], 0, parent, left, right)
            return nodes[i]
        tree_root = build(list(range(count)), header)
        h.u32(header, 0, tree_root, nodes[0], nodes[-1])
        for node in nodes:
            h.check("func_800AD818", node, label=shape)
    epsilon = struct.unpack(">f", h.original.cpu.mem_read(0x800F7D50, 4))[0]
    angle_values = (0.0, -0.0, epsilon * 0.5, -epsilon * 0.5, epsilon,
                    -epsilon, epsilon * 2, -epsilon * 2, 1.0, -999.0, float("nan"))
    for x, y in itertools.product(angle_values, repeat=2):
        h.put(0x801F7910, rng.randbytes(64))
        h.check("PSR_SFX_SetInterfaceAngle", floats=(x, y, rng.uniform(-20, 20), rng.uniform(-20, 20)))
    colours = (0.0, -0.0, 1 / 255, 0.5, 1.0, -1.0, 1.5, 256.25,
               *[rng.uniform(-2, 4) for _ in range(128)])
    for value in colours:
        h.fixture()
        h.check("PSR_SetAmbientLightStatic", BASE + 128, floats=(value, value * 0.25, -value))
    edge = (-0x80000000, -0x7FFFFFFF, -100, -1, 0, 23, 24, 25, 149, 150, 151, 255, 256, 0x7FFFFFFF)
    for i, value in enumerate((*edge, *[rng.getrandbits(32) for _ in range(150)])):
        h.put(0x80188960, rng.randbytes(16))
        h.check("PSR_SetShadowVolumeColour", value, edge[i % len(edge)], rng.getrandbits(32))


def test_batch_02(h):
    rng = h.rng
    for relation, middle in itertools.product(range(3), (False, True)):
        for _ in range(8):
            h.fixture()
            node, left, parent, between, root = [BASE + v for v in (128, 256, 384, 512, 640)]
            h.u32(node, 0, parent, left, 0)
            h.u32(left, 1, node, 0, between if middle else 0)
            h.u32(parent, 0, 0, node if relation == 1 else 0, node if relation == 2 else 0)
            h.u32(between, 0, left, 0, 0)
            h.u32(root, node if relation == 0 else parent)
            h.check("func_800AD650", node, root, label=f"relation={relation}, middle={middle}")
    for shape in ("balanced", "left", "right", "single"):
        count = 1 if shape == "single" else 31
        h.fixture()
        header = BASE + 128
        nodes = [BASE + 256 + i * 32 for i in range(count)]
        def build(indices, parent):
            if not indices:
                return 0
            pivot = len(indices) // 2 if shape == "balanced" else (len(indices) - 1 if shape == "left" else 0)
            i = indices[pivot]
            left, right = build(indices[:pivot], nodes[i]), build(indices[pivot + 1:], nodes[i])
            h.u32(nodes[i], 1, parent, left, right)
            return nodes[i]
        tree_root = build(list(range(count)), header)
        h.u32(header, 0, tree_root, nodes[0], nodes[-1])
        for node in [header, *nodes[1:]]:
            h.check("func_800AD870", node, label=shape)
    def put_floats(address, values):
        h.put(address, struct.pack(">" + "f" * len(values), *values))
    for offset in (-16, 0, 4, 16, 256):
        for _ in range(65):
            h.fixture()
            q = BASE + 256
            put_floats(q, [rng.uniform(-2, 2) for _ in range(4)])
            h.check("func_800AFC98", q + offset, q, label=f"output offset={offset}")
    dims = (0, 1, 3, 4, 7, 8, 31, 32, 255, 1024, 0x7FFFFFFF, 0x80000000, 0xFFFFFFFF)
    for width, bpp, mip in itertools.product(dims, (4, 8, 32, 0, 16, -1), (0, 1, 4, 31, 32, 63, 64, 255)):
        h.check("func_800B272C", width, rng.choice(dims), bpp, mip,
                label=f"width={width:#x}, bpp={bpp}, mip={mip}")
    for length in (0, 1, 2, 7, 31, 127):
        for _ in range(20):
            h.fixture()
            font, string = BASE, BASE + 4096
            put_floats(font + 0x908, [rng.uniform(-2, 3)])
            h.u16(font + 0x900, rng.choice((1, 16, 255, 65535)), rng.randrange(65536), rng.randrange(65536))
            h.put(font + 0x800, bytes(rng.choice((0, 1, 2, 3, 255)) for _ in range(256)))
            h.put(string, bytes(rng.randrange(1, 256) for _ in range(length)) + b"\x00")
            h.check("func_800B4800", font, string, floats=(rng.uniform(-100, 100),), label=f"length={length}")
    for function in ("func_800B6AA8", "func_800B6B74"):
        for offset in (0x10, 0x14, 0x20, 256):
            for _ in range(35):
                h.fixture()
                obj, shader = BASE + 128, BASE + 1024
                h.u32(obj, shader)
                put_floats(shader + 0x2C, [rng.choice((0.0, -0.0, 1.0, -1.0, rng.uniform(-4, 4)))])
                put_floats(obj + offset, [rng.uniform(-20, 20) for _ in range(16)])
                if function == "func_800B6AA8":
                    h.check(function, obj, obj + offset, shader, label=f"matrix offset={offset}")
                else:
                    h.check(function, obj, obj + offset, label=f"matrix offset={offset}")
    for function in ("func_800B6E14", "func_800B6EE4"):
        for output_offset in (-4, 0, 4, 16, 256, 260, 512):
            for _ in range(45):
                h.fixture()
                a, b = BASE + 256, BASE + 512
                put_floats(a, [rng.uniform(-100, 100) for _ in range(16)])
                put_floats(b, [rng.uniform(-100, 100) for _ in range(16)])
                h.check(function, a + output_offset, a, b, label=f"output offset={output_offset}")
    for offset in (-16, -4, 0, 4, 16, 64, 256):
        for _ in range(30):
            h.fixture()
            matrix = BASE + 256
            put_floats(matrix, [rng.uniform(-100, 100) for _ in range(16)])
            h.check("func_800B7438", matrix + offset, matrix, label=f"output offset={offset}")
    for case in range(400):
        h.fixture()
        values = [rng.uniform(-100, 100) for _ in range(16)]
        if case < 4:
            values = [0.0] * 16
            for i in range(4):
                values[i * 5] = (0.0, 1.0, -1.0, 2.0)[case]
        if case % 17 == 0:
            values[4:8] = values[:4]  # singular matrices still retain rounding effects
        put_floats(BASE + 128, values)
        h.check("func_800B74BC", BASE + 128)
    for _ in range(30):
        h.fixture()
        h.check("func_800B7B1C", BASE + 128)
    for offset in (-16, -4, 0, 4, 16, 64, 256):
        for _ in range(30):
            h.fixture()
            rotation = BASE + 256
            put_floats(rotation, [rng.uniform(-100, 100) for _ in range(9)])
            h.check("func_800B7B8C", rotation + offset, rotation, label=f"output offset={offset}")
    for _ in range(300):
        h.fixture()
        values = [rng.uniform(-100, 100) for _ in range(10)]
        # Finite nonzero divisors, otherwise arbitrary (including sign flips).
        if abs(values[0]) < 0.01:
            values[0] = 1.0
        if abs(values[8] - values[7]) < 0.01:
            values[8] += 1.0
        h.check("func_800B7EC4", BASE + 128, floats=values)
    channels = (0, 1, 125, 126, 127, 255, 256, 0xFFFFFFFF, 0x80000000)
    for red in channels:
        for _ in range(20):
            h.fixture()
            h.check("func_800BA620", BASE + 128, red, rng.choice(channels), rng.choice(channels),
                    rng.choice(channels), rng.getrandbits(32), rng.getrandbits(32))
    for slot, flag, remaining in itertools.product((0, 1, 2, 3, 4, 255, 0xFFFFFFFF),
                                                   (0, 1, 2, 3, 0xFFFF), (0, 1, 2, 255)):
        h.fixture(16384)
        h.put(0x801F7D64, rng.randbytes(32))
        states, flags, entries = BASE + 256, BASE + 2048, BASE + 4096
        h.u32(0x801F7D64 + 0x14, flags, entries, states)
        obj, start, maximum = rng.randrange(4), rng.randrange(8), rng.randrange(4)
        record = states + obj * 32
        h.u16(record + 0x1C, start)
        h.put(record + 0x1E, bytes((maximum, remaining)))
        if slot <= maximum:
            h.u16(flags + (start + slot) * 4, flag)
        h.check("func_800BAE78", obj, slot, label=f"slot={slot}, flag={flag}, remaining={remaining}")
        h.check("func_800BAE78", obj, slot, label="repeated removal")


def test_batch_03(h):
    rng = h.rng
    def put_floats(address, values):
        h.put(address, struct.pack(">" + "f" * len(values), *values))
    for offset in (-16, -4, 0, 4, 16, 256, 260, 512):
        for same_input in (False, True):
            for _ in range(35):
                h.fixture()
                a, b = BASE + 256, BASE + 512
                put_floats(a, [rng.uniform(-10, 10) for _ in range(16)])
                put_floats(b, [rng.uniform(-10, 10) for _ in range(16)])
                h.check("func_800B7058", a + offset, a, a if same_input else b,
                        label=f"offset={offset}, a==b={same_input}")
    threshold = struct.unpack(">d", h.original.cpu.mem_read(0x800F7FD8, 8))[0]
    for offset in (-4, 0, 4, 256):
        for case in range(120):
            h.fixture()
            matrix = BASE + 256
            values = [rng.uniform(-10, 10) for _ in range(9)]
            if case < 10:
                diagonal = (0, 1, -1, threshold * 0.5, threshold * 2)[case % 5]
                values = [1, 0, 0, 0, 1, 0, 0, 0, diagonal]
            put_floats(matrix, values)
            h.check("func_800B7C04", matrix + offset, matrix, label=f"offset={offset}, case={case}")
    for capacity in (0, 1, 199, 200, 201, 215, 250):
        for _ in range(12):
            h.fixture(16384)
            h.u32(0x80188640, BASE)
            h.u32(0x801888BC, capacity)
            for i in range(251):
                pending = rng.choice((0, 1, 2, 0xFFFF)) if i < 200 else (rng.randrange(1, 20) if i < 210 else 0)
                h.u16(BASE + i * 40 + 0x16, pending)
                h.u32(BASE + i * 40 + 0x18, rng.choice((0, 1, 0xEFFF, 0xF000, 0xF001, 0xFFFFFFFF)))
            h.check("func_800AEDA0", label=f"capacity={capacity}")
    for frames in (0, 1, 2, 8, 32):
        for _ in range(50):
            h.fixture()
            character, table, cursor, mapping, events = BASE, BASE + 256, BASE + 512, BASE + 1024, BASE + 2048
            h.u16(character + 0x32, 4)
            h.u32(character + 0x38, table)
            animation = rng.randrange(5)
            h.u16(table + min(animation, 3) * 16 + 4, frames)
            h.u32(table + min(animation, 3) * 16 + 8, events, mapping)
            h.put(mapping, bytes(rng.choice((0, 1, 2, 3, 255)) for _ in range(64)))
            for i in range(4):
                h.u16(events + i * 32 + 16, rng.choice((0, 1, 32767, 32768, 65535)))
            current = rng.randrange(max(1, frames + 1))
            target = rng.choice((-1, 0, max(0, frames - 1), frames, current))
            h.u16(cursor, current)
            h.check("func_800AF478", character, animation, cursor, target,
                    label=f"frames={frames}, current={current}, target={target}")
    for count, with_backup in itertools.product((0, 1, 2, 8, 32), (False, True)):
        for _ in range(20):
            h.fixture()
            character, name, replacement, shaders, mapping, saved = [BASE + x for x in (0, 128, 256, 512, 1024, 1536)]
            h.u32(character + 12, count, shaders)
            h.u32(replacement + 0x10, mapping)
            index, value = rng.randrange(8), rng.randrange(65536)
            h.u32(mapping + index * 8 + 4, value)
            name_bytes = rng.randbytes(4) if rng.randrange(2) else b"SKIN"
            h.put(name, name_bytes)
            def signed(value):
                return value if value < 128 else value - 256
            key = ((name_bytes[0] << 24) | (signed(name_bytes[1]) << 16) |
                   (signed(name_bytes[2]) << 8) | signed(name_bytes[3])) & 0xFFFFFFFF
            for i in range(count):
                h.u32(shaders + i * 8, key if rng.randrange(3) else rng.getrandbits(32), rng.getrandbits(32))
            h.check("CHR_OverrideSkinnedCharacterShader", character, name, replacement, index, saved if with_backup else 0)
            # Exercise undo independently too, including absent match / empty lists.
            if not with_backup:
                h.u32(saved, replacement, value, key, 0x12345678)
            h.check("CHR_UndoOverrideSkinnedCharacterShader", character, saved)
    for _ in range(220):
        h.fixture(16384)
        states, flags, state = BASE + 256, BASE + 2048, 0x801F7D64
        count = rng.randrange(1, 6)
        object_id = rng.randrange(count)
        record = states + object_id * 32
        start, length = rng.randrange(33), rng.randrange(9)
        h.u32(state + 0x14, flags, BASE + 4096, states, count, rng.choice((0xFFFFFFFF, 0, start, 63)))
        h.u32(0x801888AC, 64)
        for i in range(64):
            h.u16(flags + i * 4, rng.choice((0, 1, 3)), rng.randrange(17))
        h.u16(record + 0x1C, start)
        h.put(record + 0x1E, bytes((length, rng.randrange(256))))
        h.check("func_800BAF00", object_id, label=f"object={object_id}, count={count}, span={start}+{length}")
    for initial in (-1, 0, 1, 15, 31, 32, 100):
        for _ in range(40):
            h.fixture()
            character, table, frame, mapping = BASE, BASE + 256, BASE + 512, BASE + 1024
            h.u16(character + 0x32, 2)
            h.u32(character + 0x38, table)
            for index in range(2):
                h.u16(table + index * 16 + 2, 31, 32)
                h.u32(table + index * 16 + 12, mapping)
            keys = [rng.choice((rng.randrange(64), 255, 255)) for _ in range(32)]
            keys[0], keys[-1] = 0, 63
            h.put(mapping, bytes(keys))
            put_floats(frame, [rng.uniform(0, 30.99)])
            h.u16(frame + 4, initial & 0xFFFF, rng.randrange(34))
            put_floats(frame + 8, [rng.uniform(-1, 2)])
            h.check("CHRI_InitCharacterFrame", frame, character, rng.choice((0, 1, 2, 0xFFFFFFFF)), label=f"initial={initial}")
    h.fixture()
    h.u32(BASE + 0x38, 0)
    h.check("CHRI_InitCharacterFrame", BASE + 512, BASE, 0, label="null animation table")
    for _ in range(180):
        h.fixture(16384)
        geometry, animation, objects, shader, matrices = [BASE + x for x in (0, 128, 512, 2048, 4096)]
        h.u32(geometry, 4)
        h.u32(geometry + 8, objects)
        index, start, duration = rng.randrange(6), rng.choice((-1, 0, 5, 100)), rng.choice((-1, 0, 1, 4))
        h.u32(animation, index, start)
        h.u32(animation + 12, duration)
        h.u32(animation + 0x1C, matrices)
        for obj in range(4):
            h.u32(objects + obj * 156, shader)
        put_floats(shader + 0x2C, [rng.uniform(-3, 3)])
        put_floats(matrices, [rng.uniform(-20, 20) for _ in range(128)])
        h.check("func_800AE640", geometry, animation)
        h.check("func_800AE684", geometry, animation, rng.choice((-1, 0, 5, 6, 8, 9, 100, 103, 104)))
    for levels, bpp in itertools.product((0, 1, 2, 3, 8, 16, 32, 64), (0, 4, 8, 16, 32, -1)):
        for _ in range(5):
            h.check("func_800B2808", rng.randrange(2049), rng.randrange(2049), bpp, levels)
    for flip in (0, 1, 2, 0xFFFFFFFF):
        h.u32(0x801887C8, flip)
        for _ in range(60):
            h.fixture()
            values = [rng.uniform(-10, 10) for _ in range(13)]
            if abs(values[8] - values[7]) < 0.01:
                values[8] += 1
            h.check("func_800B7D6C", BASE + 128, floats=values)
    for _ in range(100):
        h.fixture()
        h.check("GXInitLightPos", BASE + 128, floats=tuple(rng.uniform(-100, 100) for _ in range(3)))
    for offset in (-4, 0, 4, 8, 12, 128):
        for _ in range(12):
            h.fixture()
            h.check("GXInitLightColor", BASE + 128, BASE + 128 + offset)
    for channels in (0, 1, 2, 3, 7, 8, 255, 256, 0xFFFFFFFF, *[rng.getrandbits(32) for _ in range(70)]):
        h.fixture()
        h.u32(0x8025AAA8, BASE)
        h.u32(0xCC008000, rng.getrandbits(32))
        h.check("GXSetNumChans", channels)
    for index in range(4):
        for _ in range(80):
            h.fixture()
            values = [rng.uniform(-2, 3) for _ in range(3)] + [rng.uniform(-1, 1) for _ in range(3)]
            h.check("PSR_SetDirectionalLightStatic", BASE + 128, index, floats=values)


def test_batch_04(h):
    rng = h.rng
    for function in ("CHR_SetNumberOfLights", "func_800B5D18"):
        for count in (0, 1, 2, 3, 15, 16, 17, 31, 32, 63, 64, 65535, 0xABCD0003):
            h.fixture()
            h.put(0x801F0200, rng.randbytes(512))
            h.put(0x80188640, rng.randbytes(32))
            if function == "CHR_SetNumberOfLights":
                h.check(function, count)
            else:
                h.check(function, BASE + 128, count)
    for function in ("func_800B0B48", "func_800B5CF8"):
        for _ in range(100):
            h.fixture()
            h.put(0x801F0200, rng.randbytes(512))
            h.put(0x80188640, rng.randbytes(32))
            values = tuple(rng.uniform(-2, 3) for _ in range(3))
            h.check(function, *(() if function == "func_800B0B48" else (BASE + 128,)), floats=values)
    for function in ("CHR_SetDirectionalLight", "func_800B5D38"):
        for index in range(4):
            for _ in range(35):
                h.fixture()
                h.put(0x801F0200, rng.randbytes(512))
                h.put(0x80188640, rng.randbytes(32))
                values = tuple([rng.uniform(-2, 3) for _ in range(3)] + [rng.uniform(-1, 1) for _ in range(3)])
                args = (index,) if function == "CHR_SetDirectionalLight" else (BASE + 128, index)
                h.check(function, *args, floats=values)
    for _ in range(80):
        h.put(0x80188720, rng.randbytes(48))
        h.check("PSR_SetCurrentLightingEnv", rng.getrandbits(32))
        h.check("func_800B5AF4")
    for function in ("GXSetChanAmbColor", "GXSetChanMatColor"):
        for channel in (-0x80000000, -1, 0, 1, 2, 3, 4, 5, 6, 255, 0x7FFFFFFF):
            for offset in (0xA8, 0xAC, 0xB0, 0xB4, 1024):
                h.fixture()
                h.u32(0x8025AAA8, BASE)
                h.u32(0xCC008000, rng.getrandbits(32))
                h.check(function, channel, BASE + offset, label=f"channel={channel}, colour offset={offset:#x}")
    for function in ("GXSetDispCopyFrame2Field", "GXSetCopyClamp", "GXSetDispCopyGamma"):
        for mode in (0, 1, 2, 3, 4, 7, 8, 15, 16, 255, 256, 0x80000000, 0xFFFFFFFF,
                     *[rng.getrandbits(32) for _ in range(100)]):
            h.fixture()
            h.u32(0x8025AAA8, BASE)
            h.check(function, mode)
    for _ in range(180):
        h.fixture()
        h.u32(0x8025AAA8, BASE)
        h.check("GXSetCopyClear", BASE + 1024, rng.getrandbits(32))
    for aa, vertical in itertools.product((0, 1, 2, 255, 256, 0x80000000, 0xFFFFFFFF), repeat=2):
        for _ in range(5):
            h.fixture()
            h.u32(0x8025AAA8, BASE)
            samples = BASE + 1024 if aa & 255 else 0
            coefficients = BASE + 2048 if vertical & 255 else 0
            h.check("GXSetCopyFilter", aa, samples, vertical, coefficients,
                    label=f"antialias={aa:#x}, filter={vertical:#x}")
    for clear, pixel_format, z_comparison in itertools.product(
            (0, 1, 2, 3, 255, 256, 0xFFFFFFFF), range(8), (0, 1)):
        for _ in range(3):
            h.fixture()
            h.u32(0x8025AAA8, BASE)
            mode = (rng.getrandbits(32) & ~0x47) | pixel_format | (z_comparison << 6)
            h.u32(BASE + 0x1DC, mode)
            h.check("GXCopyDisp", rng.getrandbits(32), clear,
                    label=f"clear={clear:#x}, format={pixel_format}, compare={z_comparison}")


def test_batch_05(h):
    rng = h.rng
    # Build valid trees incrementally on both machines. Every rotation/recolour
    # is compared, followed by an independent red/black-tree invariant check.
    sequences = [list(range(64)), list(reversed(range(64))),
                 [x for i in range(32) for x in (i, 63 - i)]]
    sequences += [rng.sample(range(512), 64) for _ in range(20)]
    for trial, sequence in enumerate(sequences):
        h.fixture(16384)
        root, header = BASE + 128, BASE + 160
        h.u32(root, 0)
        h.u32(header, 1, 0, 0, 0)
        keys = {}
        def get(address):
            return int.from_bytes(h.original.cpu.mem_read(address, 4), "big")
        def validate(node, parent, lower, upper):
            if not node:
                return 1
            assert get(node + 4) == parent, "tree parent link"
            assert lower < keys[node] < upper, "tree search ordering"
            left, right = get(node + 8), get(node + 12)
            if get(node) == 0:
                assert not left or get(left) == 1, "red left child"
                assert not right or get(right) == 1, "red right child"
            a = validate(left, node, lower, keys[node])
            b = validate(right, node, keys[node], upper)
            assert a == b, "tree black height"
            return a + (get(node) == 1)
        for i, key in enumerate(sequence):
            node = BASE + 512 + i * 32
            keys[node] = key
            parent, current, child_offset = header, get(root), 0
            while current:
                parent = current
                child_offset = 8 if key < keys[current] else 12
                current = get(current + child_offset)
            h.u32(node, rng.getrandbits(32), parent, 0, 0)
            h.u32(parent + child_offset if parent != header else root, node)
            h.check("func_800AD6B0", node, root, label=f"trial={trial}, insertion={i}")
            tree_root = get(root)
            assert get(tree_root) == 1, "black root"
            validate(tree_root, header, -1, 10000)
    for channel, attenuation, lights in itertools.product((0, 1, 2, 3, 4, 5, 0xFFFFFFFF),
                                                         (0, 1, 2, 0xFFFFFFFF), range(0, 256, 7)):
        h.fixture()
        h.u32(0x8025AAA8, BASE)
        h.check("GXSetChanCtrl", channel, rng.getrandbits(32), rng.getrandbits(32),
                rng.getrandbits(32), lights, rng.getrandbits(32), attenuation)
    for format in (*range(256), 0x80000000, 0xFFFFFFFF):
        for alias in (False, True):
            h.fixture()
            first, second = BASE + 1024, BASE + (1024 if alias else 1028)
            h.check("func_800A70C8", format, first, second)
    dimensions = (0, 1, 2, 3, 7, 8, 31, 32, 63, 64, 1024, 65535, 65536, 0xFFFFFFFF)
    for format, mipmap in itertools.product((*range(64), 255, 0xFFFFFFFF), (0, 1, 2, 256, 257)):
        for _ in range(3):
            h.check("GXGetTexBufferSize", rng.choice(dimensions), rng.choice(dimensions), format,
                    mipmap, rng.choice((0, 1, 2, 8, 16, 255, 256, 0xFFFFFFFF)))
    for format in (*range(64), 255, 0xFFFFFFFF):
        for offsets in ((0, 4, 8), (0, 0, 0), (0, 4, 0), (0, 0, 4), (0, 4, 4)):
            h.fixture()
            outputs = [BASE + 1024 + offset for offset in offsets]
            h.check("__GetImageTileCount", format, rng.choice(dimensions), rng.choice(dimensions), *outputs)
    for _ in range(250):
        h.fixture()
        h.check("GXInitTlutObj", BASE + 128, rng.getrandbits(32), rng.getrandbits(32), rng.getrandbits(32))
        h.check("GXInitTlutRegion", BASE + 256, rng.getrandbits(32), rng.getrandbits(32))
    for even, odd in itertools.product(range(3), (0, 1, 2, 3, 4, 0xFFFFFFFF)):
        for _ in range(15):
            h.fixture()
            h.check("GXInitTexCacheRegion", BASE + 128, rng.getrandbits(32), rng.getrandbits(32),
                    even, rng.getrandbits(32), odd)
    # Single-bit probes include both overflow integer arguments on the PPC ABI stack.
    indirect_cases = [[rng.getrandbits(32) for _ in range(10)] for _ in range(300)]
    for parameter in range(10):
        for bit in range(32):
            args = [0] * 10
            args[parameter] = 1 << bit
            indirect_cases.append(args)
    for args in indirect_cases:
        h.fixture()
        h.u32(0x8025AAA8, BASE)
        h.check("GXSetTevIndirect", *args)
    for stage in (*range(16), 255, 256, 0xFFFFFFFF):
        h.fixture()
        h.u32(0x8025AAA8, BASE)
        h.check("GXSetTevDirect", stage)
    for stage in (*range(8), 0x80000000, 0xFFFFFFFF):
        for _ in range(30):
            h.fixture()
            h.u32(0x8025AAA8, BASE)
            h.check("GXSetIndTexCoordScale", stage, rng.getrandbits(32), rng.getrandbits(32))
    for _ in range(180):
        h.fixture()
        h.u32(0x8025AAA8, BASE)
        h.check("GXSetNumIndStages", rng.getrandbits(32))
        h.check("__GXSetIndirectMask", rng.getrandbits(32))
        h.check("__GXFlushTextureState")
        h.check("GXInvalidateTexAll")
        h.check("GXSetTevColor", rng.getrandbits(32), BASE + 1024)


def test_batch_06(h):
    rng = h.rng
    def fixture():
        h.fixture()
        h.u32(0x8025AAA8, BASE)
    stages = (*range(16), 31, 32, 0xFFFFFFFF, 0x80000000, 0x7FFFFFFF)
    for stage, mode in itertools.product(stages, range(5)):
        fixture()
        h.check("GXSetTevOp", stage, mode)
    for function in ("GXSetTevColorIn", "GXSetTevAlphaIn"):
        for stage in stages:
            for _ in range(16):
                fixture()
                h.check(function, stage, *[rng.getrandbits(32) for _ in range(4)])
    for function in ("GXSetTevColorOp", "GXSetTevAlphaOp"):
        for stage, operation in itertools.product(stages, (0, 1, 2, 7, 8, 9, 14, 15, 0xFFFFFFFF, 0x80000000)):
            fixture()
            h.check(function, stage, operation, *[rng.getrandbits(32) for _ in range(4)])
    for index in (*range(4), 255, 256, 0xFFFFFFFF):
        for _ in range(25):
            fixture()
            h.check("GXSetTevKColor", index, BASE + 2048)
    for function in ("GXSetTevKColorSel", "GXSetTevKAlphaSel"):
        for stage in stages:
            for selector in (0, 1, 15, 16, 31, 32, 255, 0xFFFFFFFF):
                fixture()
                h.check(function, stage, selector)
    for stage, raster, texture in itertools.product(stages, (0, 1, 3, 4, 0xFFFFFFFF), (0, 2, 3, 4, 0xFFFFFFFF)):
        fixture()
        h.check("GXSetTevSwapMode", stage, raster, texture)
    for index in (*range(4), 7, 8, 0xFFFFFFFF):
        for _ in range(40):
            fixture()
            h.check("GXSetTevSwapModeTable", index, *[rng.getrandbits(32) for _ in range(4)])
    for _ in range(350):
        fixture()
        h.check("GXSetAlphaCompare", *[rng.getrandbits(32) for _ in range(5)])
    for format in (*range(32), 255, 0xFFFFFFFF, 0x80000000):
        for _ in range(8):
            fixture()
            h.check("GXSetZTexture", rng.getrandbits(32), format, rng.getrandbits(32))
    for stage, coordinate, texture_map in itertools.product(stages, (-1, 0, 7, 8, 255),
                                                            (0, 7, 8, 255, 256, 257, 0xFFFFFFFF)):
        fixture()
        h.check("GXSetTevOrder", stage, coordinate, texture_map, rng.choice((*range(9), 255)))
    for count in (*range(18), 255, 256, 0xFFFFFFFF, 0x80000000, *[rng.getrandbits(32) for _ in range(60)]):
        fixture()
        h.check("GXSetNumTevStages", count)
    for function in ("GXSetTexRegionCallback", "GXSetTlutRegionCallback"):
        for callback in (0, 1, 0x80000000, 0xFFFFFFFF, *[rng.getrandbits(32) for _ in range(50)]):
            fixture()
            h.check(function, callback)
            h.check(function, 0, label="clear installed callback")
    # State is intentionally retained across these per-stage material sequences.
    # They exercise interactions between presets, input fields and swap selectors.
    fixture()
    for stage in range(16):
        h.check("GXSetTevOp", stage, stage % 5)
        h.check("GXSetTevColorIn", stage, 15, 8, 10, 0)
        h.check("GXSetTevAlphaIn", stage, 7, 4, 5, 0)
        h.check("GXSetTevColorOp", stage, stage % 2, 0, 1, 1, stage % 4)
        h.check("GXSetTevAlphaOp", stage, 8 + stage % 8, 0, 0, 1, stage % 4)
        h.check("GXSetTevSwapMode", stage, stage % 4, (stage + 1) % 4)
        h.check("GXSetTevKColorSel", stage, stage + 8)
        h.check("GXSetTevKAlphaSel", stage, stage + 16)
        h.check("GXSetTevOrder", stage, stage % 8, stage % 8, stage % 6)


def test_batch_07(h):
    rng = h.rng
    def fixture():
        h.fixture()
        h.u32(0x8025AAA8, BASE)
        h.u32(BASE + 0x4C8, 0x800A8F64, 0x800A9060)
    dimensions = (0, 1, 2, 3, 4, 7, 8, 31, 32, 255, 1024, 65535, 65536, 0xFFFFFFFF)
    for format, mip in itertools.product((*range(32), 0xFFFFFFFF), (0, 1, 2, 256, 0xFFFFFFFF)):
        for _ in range(5):
            fixture()
            args = (BASE + 2048, rng.getrandbits(32), rng.choice(dimensions), rng.choice(dimensions),
                    format, rng.getrandbits(32), rng.getrandbits(32), mip)
            h.check("GXInitTexObj", *args)
            h.check("GXGetTexObjFmt", args[0])
            h.check("GXGetTexObjMipMap", args[0])
            h.check("GXInitTexObjCI", *args, rng.getrandbits(32))
    for width, height, mip in ((0, 0, 0), (0, 0, 1), (1, 1, 1), (32, 16, 1), (65535, 65535, 1)):
        fixture()
        h.check("GXInitTexObj", BASE + 2048, 0x81234560, width, height, 6, 1, 2, mip,
                label=f"dimension boundary {width}x{height}")
    for id, format, mip, indexed in itertools.product(range(8), (0, 6, 8, 9, 10, 14, 22), (0, 1), (False, True)):
        fixture()
        obj, region = BASE + 2048, BASE + 4096
        args = (obj, 0x81234560, rng.randrange(1, 1025), rng.randrange(1, 1025), format, id % 3, (id + 1) % 3, mip)
        if indexed:
            h.check("GXInitTexObjCI", *args, rng.randrange(20))
        else:
            h.check("GXInitTexObj", *args)
        h.check("GXInitTexCacheRegion", region, mip, 0, 0, 0x80000, 1)
        h.check("GXLoadTexObjPreLoaded", obj, region, id)
        h.check("GXLoadTexObjPreLoaded", obj, region, id, label="repeat load")
        h.check("GXLoadTexObj", obj, id, label="real original region callback")
    for palette in range(20):
        for _ in range(8):
            fixture()
            obj = BASE + 3072
            h.check("GXInitTlutObj", obj, rng.getrandbits(32), rng.getrandbits(32), rng.getrandbits(32))
            h.check("GXLoadTlut", obj, palette, label="real original palette callback")
    for texture, coordinate in itertools.product(range(8), repeat=2):
        for _ in range(4):
            fixture()
            h.check("__SetSURegs", texture, coordinate)
    for stages, indirect, manual in itertools.product((1, 2, 8, 16), range(8), (0, 1, 0x55, 255, 0x100000FF)):
        fixture()
        general = rng.getrandbits(32) & ~(0x70000 | 0x3C00)
        h.u32(BASE + 0x204, general | ((stages - 1) << 10) | (indirect << 16))
        h.u32(BASE + 0x594, manual, rng.getrandbits(32))
        for stage in range(16):
            h.u32(BASE + 0x554 + stage * 4, rng.choice((*range(8), 255, *range(256, 264), 511)))
        h.check("__GXSetSUTexRegs", label=f"TEV={stages}, indirect={indirect}, manual={manual:#x}")
    for mode in (0, 1, 2, 3, 4, 0xFFFFFFFF, 0x80000000):
        for _ in range(4):
            fixture()
            h.check("__GXSetTmemConfig", mode)
    for _ in range(100):
        fixture()
        h.check("__GXSetGenMode")
    for function in ("GXSetDispCopySrc", "GXSetTexCopySrc"):
        for _ in range(150):
            fixture()
            h.check(function, *[rng.getrandbits(32) for _ in range(4)])
    for width in (*dimensions, *[rng.getrandbits(32) for _ in range(120)]):
        fixture()
        h.check("GXSetDispCopyDst", width)
    for format in (*range(64), 0x80000000, 0xFFFFFFFF):
        for _ in range(6):
            fixture()
            h.check("GXSetTexCopyDst", rng.choice(dimensions), rng.choice(dimensions), format, rng.getrandbits(32))
    for count in (0, 1, 2, 8, 32):
        for _ in range(35):
            fixture()
            geometry, name, table = BASE + 2048, BASE + 2304, BASE + 3072
            h.u32(geometry + 12, count, table)
            raw = rng.randbytes(4) if rng.randrange(2) else b"SKIN"
            h.put(name, raw)
            signed = lambda v: v if v < 128 else v - 256
            key = ((raw[0] << 24) | (signed(raw[1]) << 16) | (signed(raw[2]) << 8) | signed(raw[3])) & 0xFFFFFFFF
            for i in range(count):
                h.u32(table + i * 8, rng.getrandbits(32))
            if count and rng.randrange(2):
                h.u32(table + rng.randrange(count) * 8, key)
            h.check("PSR_ReturnIndependentShaderFromID", geometry, name)


def test_batch_08(h):
    rng = h.rng
    def fixture():
        h.fixture()
        h.u32(0x8025AAA8, BASE)
    flags = (0, 1, 2, 3, 4, 7, 8, 15, 127, 128, 255, 256, 0x80000000, 0xFFFFFFFF)
    for function in ("GXSetNumTexGens", "GXSetCullMode", "GXSetCoPlanar", "GXSetClipMode",
                     "GXSetColorUpdate", "GXSetAlphaUpdate", "GXSetZCompLoc", "GXSetDither"):
        for value in (*flags, *[rng.getrandbits(32) for _ in range(75)]):
            fixture()
            h.check(function, value)
    for _ in range(300):
        fixture()
        h.check("GXSetScissor", *[rng.getrandbits(32) for _ in range(4)])
    for left, top in itertools.product((0, 1, 342, 343, 640, 2047, 0xFFFFFFFF, 0xFFFFFEAA), repeat=2):
        fixture()
        h.check("GXSetScissorBoxOffset", left, top)
    for mode, source, destination in itertools.product((0, 1, 2, 3, 4, 5, 0x80000000, 0xFFFFFFFF), range(8), range(8)):
        fixture()
        h.check("GXSetBlendMode", mode, source, destination, rng.getrandbits(32))
    for enable, function, update in itertools.product(flags, range(8), (0, 1, 2, 0xFFFFFFFF)):
        fixture()
        h.check("GXSetZMode", enable, function, update)
    for format, depth in itertools.product(range(8), (*range(8), 255, 0xFFFFFFFF)):
        for no_change in (False, True):
            fixture()
            if no_change:
                mapped = int.from_bytes(h.original.cpu.mem_read(0x801881C0 + format * 4, 4), "big")
                old = rng.getrandbits(32) & ~63
                h.u32(BASE + 0x1DC, old | (mapped & 7) | ((depth & 7) << 3))
            h.check("GXSetPixelFmt", format, depth, label=f"format={format}, depth={depth}, unchanged={no_change}")
            h.check("GXSetPixelFmt", format, depth, label="repeat format")
    for function in ("GXSetDstAlpha", "GXSetFieldMask", "GXSetFieldMode"):
        for first, second in itertools.product(flags, repeat=2):
            fixture()
            h.check(function, first, second)
    # Exercise related cached fields in the order used by an ordinary render pass.
    for format in range(8):
        fixture()
        h.check("GXSetPixelFmt", format, 0)
        h.check("GXSetZCompLoc", 1)
        h.check("GXSetZMode", 1, 3, 1)
        h.check("GXSetBlendMode", 1, 4, 5, 3)
        h.check("GXSetColorUpdate", 1)
        h.check("GXSetAlphaUpdate", 1)
        h.check("GXSetDither", 0)
        h.check("GXSetDstAlpha", 1, 255)
        h.check("GXSetScissor", 0, 0, 640, 480)
        h.check("GXSetScissorBoxOffset", 0, 0)
        h.check("GXSetCullMode", format % 4)
        h.check("GXSetCoPlanar", 0)
        h.check("GXSetNumTexGens", 1)
        h.check("GXSetClipMode", 0)
        h.check("GXSetFieldMask", 1, 1)
        h.check("GXSetFieldMode", 0, 0)


def test_batch_09(h):
    rng = h.rng
    def fixture():
        h.fixture()
        h.u32(0x8025AAA8, BASE)
    attributes = (*range(32), 255, 0xFFFFFFFF)
    for attribute, kind in itertools.product(attributes, (0, 1, 2, 3, 4, 255, 0xFFFFFFFF)):
        fixture()
        h.check("GXSetVtxDesc", attribute, kind)
        h.check("func_800A488C", attribute, BASE + 4096)
    for attribute in attributes:
        for offset in (0x14, 0x18, 0x4D4, 4096):
            fixture()
            h.check("func_800A488C", attribute, BASE + offset, label=f"output={offset:#x}")
    for length in (0, 1, 2, 8, 26, 64):
        for _ in range(12):
            fixture()
            values = [v for _ in range(length) for v in (rng.randrange(40), rng.getrandbits(32))]
            h.u32(BASE + 4096, *values, 255, 0)
            h.check("func_800A4424", BASE + 4096, label=f"length={length}")
    for regular, nbt in itertools.product((0, 1, 255), repeat=2):
        for _ in range(25):
            fixture()
            h.put(BASE + 0x4D4, bytes((regular, nbt)))
            h.check("__GXSetVCD")
    for enabled in (0, 1, 2, 65535):
        for _ in range(100):
            fixture()
            h.u16(BASE + 4, enabled)
            h.check("__GXCalculateVLim")
    for _ in range(80):
        fixture()
        h.check("GXClearVtxDesc")
    for format, attribute in itertools.product(range(8), attributes):
        for count in (0, 1, 2, 3, 0xFFFFFFFF):
            fixture()
            h.check("GXSetVtxAttrFmt", format, attribute, count, rng.getrandbits(32), rng.getrandbits(32))
            h.check("func_800A4FF0", format, attribute, BASE + 4096, BASE + 4100, BASE + 4104)
    for attribute in attributes:
        for aliases in ((4096, 4096, 4096), (4096, 4100, 4099), (0x1C, 0x3C, 0x5C), (0x1C, 0x1C, 0x1F)):
            fixture()
            h.check("func_800A4FF0", 0, attribute, *[BASE + offset for offset in aliases], label=f"aliases={aliases}")
    for format, length in itertools.product(range(8), (0, 1, 2, 8, 26)):
        for _ in range(4):
            fixture()
            address = BASE + 4096
            for i in range(length):
                h.u32(address + i * 16, rng.randrange(40), rng.choice((0, 1, 2, 3)), rng.getrandbits(32))
                h.put(address + i * 16 + 12, bytes((rng.randrange(256),)))
            h.u32(address + length * 16, 255)
            h.check("GXSetVtxAttrFmtv", format, address, label=f"length={length}")
    for mask in range(256):
        fixture()
        h.put(BASE + 0x5AB, bytes((mask,)))
        h.check("__GXSetVAT", label=f"dirty={mask:#x}")
    for attribute in attributes:
        for _ in range(10):
            fixture()
            h.check("GXSetArray", attribute, rng.getrandbits(32), rng.getrandbits(32))
    for _ in range(32):
        fixture()
        h.check("GXInvalidateVtxCache")
    for index in (0, 1, 4, 5, 6, 8, 255, 256, 0xFFFFFFFF, 0x80000000):
        for _ in range(12):
            fixture()
            h.check("__GXSetMatrixIndex", index)
            h.check("GXSetCurrentMtx", index)
    def floats(address, values):
        h.put(address, struct.pack(">" + "f" * len(values), *values))
    for _ in range(280):
        fixture()
        values = [rng.uniform(-1000, 1000) for _ in range(4)] + [rng.uniform(-1, 1), rng.uniform(-1, 1)]
        floats(BASE + 0x4F4, values)
        floats(BASE + 0x50C, [rng.uniform(-100, 100), rng.choice((0.0, 1.0, 16777215.0))])
        h.check("__GXSetViewport")
        h.check("GXSetViewport", floats=values)
    # Stateful position/normal/colour/texture layout used by model draw packets.
    fixture()
    h.check("GXClearVtxDesc")
    for attribute, kind in ((0, 1), (9, 2), (10, 2), (11, 1), (13, 2), (14, 3)):
        h.check("GXSetVtxDesc", attribute, kind)
    for attribute, count, kind, fraction in ((9, 1, 4, 0), (10, 0, 3, 0), (11, 1, 5, 0), (13, 1, 3, 8), (14, 1, 4, 0)):
        h.check("GXSetVtxAttrFmt", 0, attribute, count, kind, fraction)
    h.check("__GXSetVCD")
    h.check("__GXSetVAT")
    h.u16(BASE + 4, 1)
    h.check("__GXCalculateVLim")



def test_batch_10(h):
    rng = random.Random(0xA530C)
    def fixture():
        h.fixture()
        h.u32(0x8025AAA8, BASE)
        h.u32(0x80259D1C, 0xCC000000)
        h.u32(0x80259D20, 0xCC001000)
        h.u32(0x80259CE4, rng.getrandbits(32))
        h.put(0xCC000000, rng.randbytes(32))
        h.put(0xCC001000, rng.randbytes(32))
    flags = (0, 1, 2, 3, 7, 8, 255, 256, 0x10000, 0xFFFFFFFF, 0x80000000)
    for _ in range(80):
        fixture()
        h.check("GXInitFifoLimits", BASE + 0x1000, rng.getrandbits(32), rng.getrandbits(32))
        h.check("GXGetGPFifo")
        h.check("GXReadDrawSync")
        h.check("GXClearGPMetric")
        h.check("__GXFifoReadEnable")
        h.check("__GXFifoReadDisable")
    for high, low in itertools.product(flags, repeat=2):
        fixture()
        h.check("__GXFifoLink", high)
        h.check("__GXWriteFifoIntEnable", high, low)
        h.check("__GXWriteFifoIntReset", high, low)
    for token, value in itertools.product((0, 1, 2, 3, 4, 5, 0xFFFFFFFF, 0x80000000), flags):
        fixture()
        h.check("GXSetMisc", token, value)
    for coordinate, kind, source in itertools.product((0, 1, 2, 3, 4, 5, 6, 7, 8, 31, 0xFFFFFFFF), (0, 1, 2, 3, 9, 10, 11, 0xFFFFFFFF, 0x80000000), (*range(21), 21, 255, 0xFFFFFFFF)):
        fixture()
        h.check("GXSetTexCoordGen2", coordinate, kind, source, rng.getrandbits(32), rng.choice(flags), rng.getrandbits(32))
    for _ in range(128):
        fixture()
        h.check("GXPixModeSync")
        h.check("GXSetLineWidth", rng.getrandbits(32), rng.getrandbits(32))
        h.check("GXSetPointSize", rng.getrandbits(32), rng.getrandbits(32))
        h.check("GXEnableTexOffsets", rng.randrange(8), rng.choice(flags), rng.choice(flags))
    for count, stride in itertools.product((0, 1, 2, 3, 4, 7, 8, 31, 32), (0, 1, 2, 3, 4, 7, 8, 31, 32, 33)):
        fixture()
        h.u16(BASE + 4, count, stride)
        h.check("__GXSendFlushPrim")



def test_batch_11(h):
    rng = random.Random(0xA5988)
    def fixture():
        h.fixture()
        h.u32(0x8025AAA8, BASE)
        h.u32(0x80259D20, 0xCC001000)
        h.put(0xCC001000, rng.randbytes(32))
    flags = (0, 1, 2, 3, 4, 7, 8, 255, 256, 0xFFFFFFFF, 0x80000000)
    for first, second in itertools.product(flags, repeat=2):
        fixture()
        h.check("GXPokeAlphaMode", first, second)
        h.check("GXPokeAlphaRead", first)
        h.check("GXPokeAlphaUpdate", first)
        h.check("GXPokeColorUpdate", first)
        h.check("GXPokeDstAlpha", first, second)
        h.check("GXPokeDither", first)
        h.check("GXPokeZMode", first, second, rng.choice(flags))
        h.check("GXPokeBlendMode", first, second, rng.choice(flags), rng.getrandbits(32))
    for mode, source, destination in itertools.product(flags, range(8), range(8)):
        fixture()
        h.check("GXPokeBlendMode", mode, source, destination, rng.getrandbits(32))
    for _ in range(128):
        fixture()
        h.check("PSR_SetCurrentBackgroundTexture", rng.getrandbits(32))
        h.check("PSR_SetShadowVolumeMode", rng.getrandbits(32))
        h.check("func_800B6A90")
        h.check("func_800B6A98")
        h.check("func_800B5F94")
    for intensity in (*range(260), 0xFFFFFFFF, 0x80000000):
        fixture()
        h.check("PSR_SetShadowVolumeIntensity", intensity)
    for index, maximum in itertools.product((*range(31), 0xFFFFFFFF, 0xFFFFFFFE, 0x7FFFFFFF), flags):
        fixture()
        h.check("PSR_SetRendererMaximum", index, maximum)
    for mask in (*range(32), 0xFFFFFFFF, 0x80000000):
        for _ in range(12):
            fixture()
            # Restrict array indices to valid GX layout; randomize all other fields.
            h.u32(BASE + 0x204, rng.randrange(4) << 10 | rng.randrange(9))
            for stage in range(16):
                h.u32(BASE + 0x554 + stage * 4, rng.choice((*range(8), 255, *range(256, 264), 511)))
            h.u32(BASE + 0x594, rng.choice((0, 1, 0x55, 255)), rng.getrandbits(32))
            h.u32(BASE + 0x5AC, mask)
            h.u16(BASE + 4, rng.randrange(2))
            h.check("__GXSetDirtyState", label=f"dirty={mask:#x}")



def test_batch_12(h):
    rng = random.Random(0xA5D74)
    def fixture():
        h.fixture()
        h.u32(0x8025AAA8, BASE)
        for stage in range(16):
            h.u32(BASE + 0x554 + stage * 4, rng.choice((*range(8), 255, 256, 511)))
        h.u32(BASE + 0x594, rng.choice((0, 1, 0x55, 255)), rng.getrandbits(32))
        h.u32(BASE + 0x204, rng.randrange(16) << 10 | rng.randrange(8) << 16)
        h.u16(BASE + 4, rng.randrange(9), rng.randrange(33))
    for mask, need_flush in itertools.product((*range(32), 0xFFFFFFFF, 0x80000000), (False, True)):
        for _ in range(4):
            fixture()
            h.u32(BASE, 0 if need_flush else rng.randrange(1, 0xFFFFFFFF))
            h.u32(BASE + 0x5AC, mask)
            h.check("GXBegin", rng.getrandbits(32), rng.getrandbits(32), rng.getrandbits(32), label=f"mask={mask:#x}, flush={need_flush}")
            h.check("GXBegin", 0x90, 0, 3, label="second primitive")
            h.u32(BASE + 0x5AC, mask)
            h.u32(0x80188660, rng.getrandbits(32))
            h.u32(0x801888C8, rng.getrandbits(32))
            h.put(0x801F031C, rng.randbytes(512))
            h.check("func_800B2310")
    values = (0, 1, 2, 3, 7, 8, 15, 16, 255, 256, 65535, 65536, 0x7FFFFFFF, *[rng.randrange(0x80000000) for _ in range(100)])
    # The original arithmetic-shift loop does not terminate for negative values.
    for value in values:
        fixture()
        h.check("func_800B27B0", value)
        h.check("func_800B27D0", value, rng.randrange(0x80000000))
    for _ in range(160):
        fixture()
        h.u32(0x80188760, BASE + 0x1000)
        h.u16(BASE + 0x1004, rng.randrange(65536), rng.randrange(65536))
        h.check("func_800B65EC")
        h.check("func_800B9F2C")
        for name in ("func_800B82F8", "func_800B8518"):
            h.check(name)
        h.check("func_800B82E4", rng.choice((*range(6), 0xFFFFFFFF)))
        h.check("func_800B3F1C", floats=(rng.uniform(-10000, 10000),))
        h.check("func_800B3F28")
        h.check("func_800B3F34", rng.getrandbits(32))
        h.check("func_800B3F48")
        h.check("func_800B4B5C", rng.getrandbits(32))
        h.check("func_800B4B68")
        h.u32(0x8018876C, rng.getrandbits(32), rng.getrandbits(32))
        for first, second in ((BASE + 0x1100, BASE + 0x1104), (BASE + 0x1100, BASE + 0x1100), (0x8018876C, 0x80188770), (0x80188770, 0x8018876C)):
            h.check("func_800B654C", first, second)



def test_batch_13(h):
    rng = random.Random(0xA8A70)
    def float_data(address, count):
        values = [rng.choice((0.0, -0.0, rng.uniform(-10000, 10000))) for _ in range(count)]
        h.put(address, struct.pack(">" + "f" * count, *values))
    def fixture():
        h.fixture()
        h.u32(0x8025AAA8, BASE)
        float_data(BASE + 0x1000, 64)
    ids = (0, 1, 7, 8, 31, 63, 64, 65, 255, 256, 0xFFFFFFFF, 0x80000000)
    for index in ids:
        for _ in range(12):
            fixture()
            h.check("GXLoadPosMtxImm", BASE + 0x1000, index)
            h.check("GXLoadNrmMtxImm", BASE + 0x1000, index)
            for type in (0, 1, 2, 0xFFFFFFFF):
                h.check("GXLoadTexMtxImm", BASE + 0x1000, index, type)
            h.check("GXLoadLightObjImm", BASE + 0x1000, index)
    for type in (0, 1, 2, 255, 0xFFFFFFFF):
        for _ in range(48):
            fixture()
            h.check("GXSetProjection", BASE + 0x1000, type)
    for mode in (0.0, -0.0, 1.0, -1.0, 2.0):
        for _ in range(32):
            fixture()
            h.put(BASE + 0x1000, struct.pack(">f", mode))
            h.check("GXSetProjectionv", BASE + 0x1000)
            float_data(0x80188850, 7)
            h.put(0x80188850, struct.pack(">f", mode))
            h.check("func_800B8AEC")
    # Inputs may overlap the GX cached projection; preserve load/store order.
    for address in (BASE + 0x4DC, BASE + 0x4E0, BASE + 0x4E4):
        for type in (0, 1, 2):
            fixture()
            float_data(address, 16)
            h.check("GXSetProjection", address, type, label="overlapping cached projection")
    for address in (BASE + 0x4D8, BASE + 0x4DC, BASE + 0x4E0):
        for mode in (0.0, -0.0, 1.0, -1.0):
            fixture()
            float_data(address, 7)
            h.put(address, struct.pack(">f", mode))
            h.check("GXSetProjectionv", address, label="overlapping cached projection vector")
    for count in (0, 1, 2, 3, 8, 9, 31, 32, 33, 63):
        fixture()
        env = BASE + 0x400
        h.u16(env + 4, count)
        for i in range(count):
            float_data(env + 0x18 + i * 0x50 + 16, 12)
        h.check("func_800B5D64", env, label=f"lights={count}")
    for flags, alpha, enabled in itertools.product(range(8), (0, 1, 127, 254, 255), (False, True)):
        fixture()
        env, material, obj, definition = BASE + 0x800, BASE + 0xC00, BASE + 0xD00, BASE + 0xE00
        h.u16(env + 4, 2, rng.randrange(65536))
        for i in range(2):
            float_data(env + 0x18 + i * 0x50 + 16, 12)
        h.put(material + 0x14, bytes((flags, 0, alpha)))
        h.u32(obj, definition)
        h.u32(obj + 0x98, env if enabled else 0)
        h.u32(definition + 0x20, material)
        h.put(definition + 0x30, bytes((flags,)))
        h.check("func_800B5DBC", env if enabled else 0, material)
        h.check("func_800B5F40", obj)
    for pixel, depth_copy, clear in itertools.product(range(8), (0, 1, 255), (0, 1, 2, 255, 256, 0xFFFFFFFF)):
        fixture()
        h.u32(BASE + 0x1DC, (rng.getrandbits(32) & ~7) | pixel)
        h.put(BASE + 0x200, bytes((depth_copy,)))
        h.check("GXCopyTex", rng.getrandbits(32), clear)
    for enabled, center in itertools.product((0, 1, 2, 255, 256, 0xFFFFFFFF), (0, 1, 342, 640, 1023, 65535, 65536, 0xFFFFFFFF)):
        fixture()
        h.check("GXSetFogRangeAdj", enabled, center, BASE + 0x1000)
        h.check("GXClearBoundingBox")
    for _ in range(96):
        fixture()
        h.check("PSR_RegisterMalloc", rng.getrandbits(32))
        h.u32(0x801F7D60, rng.getrandbits(32))
        h.u32(0x80188770, rng.getrandbits(32))
        h.check("func_800B9F20")
        h.check("func_800B9DFC")



def test_batch_14(h):
    rng = random.Random(0xA6BCC)
    def fixture():
        h.fixture()
        h.u32(0x8025AAA8, BASE)
    angles = (-45.0, -1.0, -0.0, 0.0, 0.01, 1.0, 15.0, 30.0, 45.0, 60.0, 89.99, 90.0, 90.01, 120.0)
    for mode, angle in itertools.product((*range(9), 255, 0xFFFFFFFF), angles):
        fixture()
        h.check("func_800A6BCC", BASE + 0x1000, mode, floats=(angle,))
    for _ in range(200):
        fixture()
        h.check("func_800A6BCC", BASE + 0x1000, rng.randrange(7), floats=(rng.uniform(-10, 100),))
    for minimum, maximum, bias in itertools.product((-1.0, 0.0, 0.0625, 1.5, 10.0, 11.0), (-1.0, 0.0, 5.25, 10.0, 11.0), (-5.0, -4.0, -0.03125, 0.0, 3.99, 4.0, 5.0)):
        fixture()
        h.check("GXInitTexObjLOD", BASE + 0x1000, rng.randrange(6), rng.choice((0, 1, 2, 255)), rng.getrandbits(32), rng.choice((0, 1, 2, 256)), rng.getrandbits(32), floats=(minimum, maximum, bias))
    for height, quantized in itertools.product((1, 2, 3, 32, 239, 240, 479, 480, 575, 576, 1024), (1, 2, 64, 127, 128, 129, 130, 150, 192, 200, 254, 255, 256, 257, 384, 510, 511)):
        fixture()
        h.u32(BASE + 0x1E4, (rng.getrandbits(32) & ~(1023 << 10)) | ((height - 1) << 10))
        h.check("GXSetDispCopyYScale", floats=(256.0 / quantized,), label=f"height={height}, q~{quantized}")
    for type in (*range(16), 0xFFFFFFFF, 0x80000000):
        for start, end, near, far in ((0, 100, 1, 1000), (10, 10, 1, 1000), (0, 100, 1, 1), (-10, 300, 0, 1000), (100, 500, 100, 101), (0, 1, 0.01, 1000), (100, 50, 200, 100)):
            fixture()
            h.check("GXSetFog", type, BASE + 0x1000, floats=(start, end, near, far))
    for _ in range(300):
        fixture()
        near = rng.uniform(0, 1000); far = near + rng.uniform(0.5, 10000)
        start = rng.uniform(-1000, 1000); end = start + rng.uniform(0.5, 10000)
        h.check("GXSetFog", rng.randrange(16), BASE + 0x1000, floats=(start, end, near, far))
    for initial in (0x2000, 0xA000, 0x3000, 0xB000, 0x2002, 0xA002):
        h.original.initial_msr = initial; h.candidate.initial_msr = initial
        for _ in range(10):
            h.check("OSDisableInterrupts")
            h.check("OSEnableInterrupts")
        for enabled in (0, 1, 2, 255, 256, 0xFFFFFFFF, 0x80000000):
            h.check("OSRestoreInterrupts", enabled)
    h.original.initial_msr = h.candidate.initial_msr = 0x2000
    for _ in range(100):
        fixture()
        h.u32(0x802599A0, rng.choice((0, BASE + 0x1000)))
        h.u32(BASE + 0x102C, rng.choice((0, rng.getrandbits(32))))
        h.check("OSGetConsoleType")
        h.check("OSSetArenaLo", rng.getrandbits(32)); h.check("OSGetArenaLo")
        h.check("OSSetArenaHi", rng.getrandbits(32)); h.check("OSGetArenaHi")
        h.put(0xCC005000, rng.randbytes(8))
        h.check("DSPCheckMailToDSP"); h.check("func_800D0990")
        h.check("DSPReadMailFromDSP")
        h.check("DSPSendMailToDSP", rng.getrandbits(32))
        h.check("DSPCheckMailToDSP", label="after send")



def test_batch_15(h):
    rng = random.Random(0xA6308)
    def fixture():
        h.fixture()
        h.u32(0x8025AAA8, BASE)
    pairs = [(source, target) for source in (16, 32, 100, 239, 240, 479, 480, 576, 640, 1024)
             for target in (int(source * 0.75), source, min(1024, int(source * 1.25)), min(1024, source * 2))]
    pairs += [(rng.randrange(16, 800), 0) for _ in range(140)]
    for source, target in pairs:
        if not target:
            target = rng.randrange(max(1, source * 3 // 4), min(1024, source * 3 // 2) + 1)
        fixture()
        h.check("GXGetYScaleFactor", source, target, label=f"{source}->{target}")
        h.check("GXGetYScaleFactor", source | 0xABCD0000, target | 0x12340000, label="16-bit input truncation")
    exceptions = (*range(17), 31, 127, 255, 256, 511, 0xFFFFFFFF, 0x80000000)
    for exception in exceptions:
        for _ in range(8):
            fixture()
            h.u32(0x802599C4, BASE + 0x1000)
            h.check("__OSSetExceptionHandler", exception, rng.getrandbits(32))
            h.check("__OSGetExceptionHandler", exception)
    interrupts = (*range(32), 127, 255, 32767, 32768, 65535, 65536, 0xFFFFFFFF, 0x80000000)
    for interrupt in interrupts:
        for _ in range(8):
            fixture()
            table = BASE + 0x40000
            h.u32(0x80259A00, table)
            signed = ((interrupt & 65535) ^ 32768) - 32768
            h.u32(table + signed * 4, rng.getrandbits(32))
            h.check("__OSSetInterruptHandler", interrupt, rng.getrandbits(32))
            h.check("__OSGetInterruptHandler", interrupt)
    for _ in range(160):
        fixture()
        h.u32(0xCC006024, rng.getrandbits(32)); h.check("__OSGetDIConfig")
        h.check("OSCreateAlarm", BASE + 0x1000)
        h.u32(0x802594E0, rng.getrandbits(32)); h.check("OSSetCurrentHeap", rng.getrandbits(32))
        h.u32(0x800000D4, rng.getrandbits(32)); h.check("OSGetCurrentContext")
        h.u32(0x800000D8, rng.choice((BASE + 0x1000, 0, BASE + 0x1200)))
        h.check("OSClearContext", BASE + 0x1000)
        h.check("OSInitThreadQueue", BASE + 0x1000)
        h.u32(0x800000E4, rng.getrandbits(32)); h.check("OSGetCurrentThread")
    for msr, count in itertools.product((0x2000, 0xA000, 0x3002, 0xB002), (0, 1, 2, 0x7FFFFFFF, 0x80000000, 0xFFFFFFFF)):
        fixture()
        h.original.initial_msr = h.candidate.initial_msr = msr
        h.u32(0x80259A50, count)
        h.check("OSDisableScheduler")
        h.check("OSDisableScheduler", label="repeat scheduler nesting")
    h.original.initial_msr = h.candidate.initial_msr = 0x2000
    for channel, pending, active in itertools.product((*range(5), 31, 0xFFFFFFFF, 0x80000000), (0, 1, 0xFFFFFFFF), (0, 1, 2, 3, 0xFFFFFFFF)):
        fixture()
        h.u32((0x801EE1E0 + channel * 32) & 0xFFFFFFFF, pending)
        h.u32(0x80185D2C, active)
        h.check("SIIsChanBusy", channel)
    for msr, enabled, status in itertools.product(
            (0x2000, 0xA000, 0x3002, 0xB002), (0, 1),
            (0, 0x08000000, 0x80000000, 0xFFFFFFFF, 0x12345678)):
        fixture()
        h.original.initial_msr = h.candidate.initial_msr = msr
        h.u32(0xCC006434, status)
        h.put(0x801EE3C0, bytes([0xA5]) * 16)
        h.check("func_80091544", enabled,
                label=f"msr={msr:#x}, enabled={enabled}, status={status:#x}")
    for channel, status_byte, previous in itertools.product(
            range(4), (0, 8, 0x80, 0x88, 0xFF), (0, 8, 0x80, 0xFFFFFFFF)):
        fixture()
        shift = (3 - channel) * 8
        h.u32(0xCC006438, (status_byte << shift) & 0xFFFFFFFF)
        h.u32(0x80185D40 + channel * 4, previous)
        h.check("SIGetStatus", channel,
                label=f"channel={channel}, status={status_byte:#x}, prior={previous:#x}")
    for x, y, initial in itertools.product(
            (0, 1, 0xFF, 0x100, 0x1234, 0xFFFF, 0xFFFFFFFF),
            (0, 1, 0xFF, 0x100, 0x5678, 0xFFFF, 0xFFFFFFFF),
            (0, 0xFFFFFFFF, 0xA5C35A69)):
        fixture()
        h.u32(0x80185D30, initial)
        h.check("SISetXY", x, y,
                label=f"x={x:#x}, y={y:#x}, prior={initial:#x}")
    for mask, initial in itertools.product(
            (0, 1, 0xF0000000, 0xA0000000, 0x0F000000, 0xFFFFFFFF,
             0x12345678, 0x80000000),
            (0, 0xFFFFFFFF, 0xA5C35A69, 0x0000000F, 0x000000F0)):
        for function in ("SIEnablePolling", "SIDisablePolling"):
            fixture()
            h.u32(0x80185D30, initial)
            h.u32(0xCC006430, 0x12345678)
            h.u32(0xCC006438, 0x87654321)
            h.check(function, mask,
                    label=f"mask={mask:#x}, prior={initial:#x}")
    for index in (0, 1, 2, 3, 0x7FFFFFFF, 0xFFFFFFFF, 0x12345678):
        fixture()
        h.u32(0x80259E00, index)
        h.u32(0x80259E04, 0xDEADBEEF)
        h.check("func_800CAA4C", label=f"index={index:#x}")
    for active, index in itertools.product(
            (0, 1, 0xFFFFFFFF), (0, 1, 2, 3, 0xFFFFFFFF, 0x12345678)):
        fixture()
        h.u32(0x80259DC8, active)
        h.u32(0x80259DE8, index)
        h.u32(BASE + 0x1000, 0xDEADBEEF)
        h.check("func_800CA6A4", BASE + 0x1000,
                label=f"active={active:#x}, index={index:#x}")
        h.u32(0x80259DCC, active)
        h.check("func_800CA774", BASE + 0x1004,
                label=f"active={active:#x}, index={index:#x}")
    for function in ("func_800CA14C", "func_800CA200"):
        for _ in range(8):
            fixture()
            h.u32(0x80259DC0, rng.getrandbits(32))
            h.put(0x80229F10, rng.randbytes(0x80))
            h.put(0x80229E90, rng.randbytes(0x80))
            h.check(function)
    for index in range(4):
        head_node, middle_node, tail_node = BASE + 0x100, BASE + 0x200, BASE + 0x300
        for case in ("single", "head", "tail", "middle"):
            fixture()
            heads = 0x80229E90 + index * 4
            tails = 0x80229F10 + index * 4
            if case == "single":
                node = middle_node
                h.u32(node, 0, 0, 0, index)
                h.u32(heads, node); h.u32(tails, node)
            elif case == "head":
                node = head_node
                h.u32(head_node, middle_node, 0, 0, index)
                h.u32(middle_node, tail_node, head_node, 0, index)
                h.u32(tail_node, 0, middle_node, 0, index)
                h.u32(heads, head_node); h.u32(tails, tail_node)
            elif case == "tail":
                node = tail_node
                h.u32(head_node, tail_node, 0, 0, index)
                h.u32(tail_node, 0, head_node, 0, index)
                h.u32(heads, head_node); h.u32(tails, tail_node)
            else:
                node = middle_node
                h.u32(head_node, middle_node, 0, 0, index)
                h.u32(middle_node, tail_node, head_node, 0, index)
                h.u32(tail_node, 0, middle_node, 0, index)
                h.u32(heads, head_node); h.u32(tails, tail_node)
            h.check("func_800CA300", node, label=f"index={index}, case={case}")
    for source, destination, case in itertools.product(range(4), range(4),
                                                       ("single", "head", "tail", "middle")):
        fixture()
        node, first, last, destination_node = (BASE + offset for offset in
                                               (0x200, 0x100, 0x300, 0x400))
        head_table, tail_table = 0x80229E90, 0x80229F10
        if case == "single":
            h.u32(node, 0, 0, 0, source)
            h.u32(head_table + source * 4, node)
            h.u32(tail_table + source * 4, node)
        elif case == "head":
            h.u32(node, last, 0, 0, source)
            h.u32(last, 0, node, 0, source)
            h.u32(head_table + source * 4, node)
            h.u32(tail_table + source * 4, last)
        elif case == "tail":
            h.u32(first, node, 0, 0, source)
            h.u32(node, 0, first, 0, source)
            h.u32(head_table + source * 4, first)
            h.u32(tail_table + source * 4, node)
        else:
            h.u32(first, node, 0, 0, source)
            h.u32(node, last, first, 0, source)
            h.u32(last, 0, node, 0, source)
            h.u32(head_table + source * 4, first)
            h.u32(tail_table + source * 4, last)
        if destination != source:
            h.u32(destination_node, 0, 0, 0, destination)
            h.u32(head_table + destination * 4, destination_node)
            h.u32(tail_table + destination * 4, destination_node)
        h.check("func_800CA508", node, destination,
                label=f"source={source}, destination={destination}, case={case}")
    for _ in range(8):
        fixture()
        for address in (0x80259DC8, 0x80259DCC, 0x80259DD0, 0x80259DD4,
                        0x80259DE8, 0x80259DEC, 0x80259DF0, 0x80259DF4, 0x80259DF8):
            h.u32(address, rng.getrandbits(32))
        h.put(0x80229FA0, rng.randbytes(0x780))
        h.put(0x8022B620, rng.randbytes(0x780))
        h.check("func_800CA5B0")
    for callback in (0, 0x80091AEC):
        fixture()
        node = BASE + 0x200
        h.u32(0x80259DC0, node)
        h.u32(node, 0, 0, 0, 1, callback)
        h.u32(0x80229E90 + 4, node)
        h.u32(0x80229F10 + 4, node)
        h.check("func_800CA0D8", label=f"single queued node, callback={callback:#x}")
    fixture()
    skipped, queued = BASE + 0x200, BASE + 0x300
    h.u32(0x80259DC0, skipped)
    h.u32(skipped, 0, 0, queued, 0, 0)
    h.u32(queued, 0, 0, 0, 2, 0)
    h.u32(0x80229E90 + 8, queued)
    h.u32(0x80229F10 + 8, queued)
    h.check("func_800CA0D8", label="skip inactive then recycle queued node")
    for msr, flags in itertools.product((0x2000, 0xA000, 0x3002, 0xB002),
                                        (0, 1, 2, 0x7FFFFFFF, 0xFFFFFFFF)):
        fixture()
        h.original.initial_msr = h.candidate.initial_msr = msr
        task = BASE + 0x500
        h.u32(task + 8, flags)
        h.check("DSPCancelTask", task, label=f"msr={msr:#x}, flags={flags:#x}")
    for msr in (0x2000, 0xA000, 0x3002, 0xB002):
        for case, mode, new_priority, current_priority in (
                ("same task", 0, 7, 7), ("reject lower priority", 0, 9, 9),
                ("preempt without DSP mode", 0, 2, 3),
                ("preempt active DSP mode", 1, 2, 3)):
            fixture()
            h.original.initial_msr = h.candidate.initial_msr = msr
            current, task = BASE + 0x200, BASE + 0x300
            if case == "same task":
                task = current
            h.u32(current, mode, current_priority)
            h.u32(task, 0, new_priority)
            h.u32(0x80259EE0, current)
            h.u32(0x80259ED0, 0x11111111)
            h.u32(0x80259ECC, 0x22222222)
            h.u16(0xCC00500A, 0xFFFF)
            h.check("func_800D0B48", task,
                    label=f"msr={msr:#x}, {case}")
    for channel in (0, 1, 2, 3, 255, 256, 0xFFFFFFFF, 0x80000000):
        for _ in range(16):
            fixture()
            h.check("SISetCommand", channel, rng.getrandbits(32))
            h.check("SITransferCommands")
    for msr, (queued_priority, new_priority) in itertools.product(
            (0x2000, 0xA000, 0x3002, 0xB002), ((1, 5), (5, 5), (5, 10), (10, 0xFFFFFFFF))):
        fixture()
        h.original.initial_msr = h.candidate.initial_msr = msr
        current, task = BASE + 0x200, BASE + 0x300
        h.u32(0x80259EDC, current)  # DSP queue head/current task
        h.u32(0x80259ED8, current)  # DSP queue tail
        h.u32(current, 0x12345678, queued_priority, 0, 0, 0, 0, 0, 0, 0, 0, 0)
        h.u32(task, 0x87654321, new_priority, 0xA5A5A5A5, 0, 0, 0, 0, 0, 0, 0, 0)
        h.u32(current + 0x38, 0, 0)
        h.u32(task + 0x38, 0, 0)
        h.check("DSPAddTask", task,
                label=f"msr={msr:#x}, queued={queued_priority:#x}, new={new_priority:#x}")
    for value in (0, 1, 1 << 6, 0xFFFFFFFF, 0xAAAAAAAA, 0x55555555, *[rng.getrandbits(32) for _ in range(48)]):
        fixture()
        h.u32(0xCC006C00, value)
        h.check("AIGetDSPSampleRate", label=f"DSP control={value:#010x}")
    for size, used, capacity in ((0, 0, 64), (1, 0, 64), (63, 0, 64),
                                 (16, 32, 64), (0, 63, 64), (1, 62, 64),
                                 (63, 64, 128), (64, 63, 128),
                                 *[(rng.randrange(0, 64), rng.randrange(0, 64), 128)
                                   for _ in range(48)]):
        fixture()
        arena = BASE + 0x100
        h.u32(0x80188650, arena)
        h.u32(0x80188654, used)
        h.u32(0x801888F0, capacity)
        h.check("func_800B1AA8", size,
                label=f"size={size}, used={used}, capacity={capacity}")



def test_batch_16(h):
    rng = random.Random(0xB4BB0)
    def floats_at(address, values):
        h.put(address, struct.pack(">" + "f" * len(values), *values))
    def fixture():
        h.fixture(16384)
        h.u32(0x8025AAA8, BASE)
        h.u32(0x80259D20, 0xCC001000)
    for completed, submitted, token in itertools.product((0, 1, 2, 32767, 65534, 65535), (0, 1, 32767, 65535), (0, 1, 2, 32767, 65534, 65535, 65536, 0xFFFFFFFF)):
        fixture()
        h.u16(0xCC00100E, completed); h.u16(0x80188874, submitted)
        h.check("func_800B9AF8", token)
    for width, height, depth, mip in itertools.product((0, 1, 2, 7, 32, 255), (0, 1, 3, 16, 128), (1, 4, 8, 16, 24, 32), (0, 1, 2, 0xFFFFFFFF)):
        h.check("func_800B2870", width, height, depth, mip)
    for left, right in itertools.product((0, 1, 2, 0x7FFFFFFF, 0x80000000, 0xFFFFFFFF), repeat=2):
        fixture(); h.u32(BASE + 0x1000, left, right)
        h.check("func_800B28C8", BASE + 0x1000, BASE + 0x1004)
        h.check("func_800B28C8", BASE + 0x1000, BASE + 0x1000, label="same pointer")
    for count, mask in itertools.product((0, 1, 2, 7, 16, 32), (0, 1, 2, 0x7FFFFFFF, 0x80000000, 0xFFFFFFFF)):
        fixture(); h.u16(BASE + 0x30, count); h.u32(BASE + 0x34, BASE + 0x2000)
        for i in range(count):h.put(BASE + 0x2000 + i * 0x38 + 0x34, bytes((rng.choice((0, 1, 2, 31, 32, 63, 64, 255)),)))
        h.check("func_800B0A28", BASE + 0x800, BASE, mask)
        h.check("func_800B0A28", 0, BASE, mask, label="null output")
    for mode in (*range(8), 0xFFFFFFFF, 0x80000000):
        for _ in range(12):
            fixture(); h.check("func_800B4A48", mode)
    for _ in range(160):
        fixture()
        top, bottom, left, right, near, far = [rng.uniform(-100, 100) for _ in range(6)]
        h.check("C_MTXOrtho", BASE + 0x1000, floats=(top, bottom, left, right, near, far))
    for wide in (0, 1, 0xFFFFFFFF):
        for _ in range(24):
            fixture(); h.u32(0x8018884C, wide)
            floats_at(0x801886D8, (1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0))
            h.u32(0x80188708, 9, 1, 11, 1, 13, 1, 255, 0)
            h.check("func_800B4BB0", 0, 0, 0, 0, rng.getrandbits(32))
    for _ in range(160):
        fixture()
        count = rng.randrange(8); output = BASE + 0x2000 + count * 0x4C
        h.u32(0x801886BC, count); h.u32(0x801888E8, 16); h.u32(0x801886B8, BASE + 0x2000)
        descriptor = BASE + 0x1000
        h.u32(descriptor, rng.getrandbits(32), rng.getrandbits(32))
        floats_at(descriptor + 8, [rng.uniform(-100, 100) for _ in range(4)])
        h.u32(0x801F7920, rng.randrange(2)); floats_at(0x801F7924, [rng.uniform(-100, 100) for _ in range(4)])
        h.u32(0x801F7934, rng.getrandbits(32))
        h.check("func_800B40C4", descriptor, rng.choice((0, BASE + 0x1100, output + 12)), floats=[rng.uniform(-100, 100) for _ in range(4)])
    for first, second, third in itertools.product((0, 1, 0xFFFFFFFF), repeat=3):
        fixture(); h.u32(0x801887E0, first, rng.getrandbits(32), second, rng.getrandbits(32), third, rng.getrandbits(32))
        h.u32(0x801886BC, 0); h.u32(0x801888E8, 16); h.u32(0x801886B8, BASE + 0x2000)
        h.put(0x801F7A08, rng.randbytes(32)); h.u32(0x801F7920, 0)
        h.check("func_800B8088"); h.check("func_800B821C")
    for _ in range(100):
        fixture(); h.check("func_800B7F78", rng.getrandbits(32))
        h.u32(0x801887C8, rng.getrandbits(32)); h.check("func_800B6E08")
        h.u32(0x801740E0, rng.getrandbits(32)); h.check("TIME_GetElapsedGameTime__Fv")
        h.check("ResetRoundTickCounter"); h.check("TIME_GetElapsedGameTime__Fv")
        h.u32(0x801740E0, rng.getrandbits(32)); h.check("TIME_ResetAll__Fv"); h.check("TIME_GetElapsedGameTime__Fv")
        h.u32(BASE + 0x38, rng.choice((0, BASE + 0x1000)))
        h.check("CHR_ReturnNumberOfFrames", BASE, rng.choice((*range(32), 0xFFFFFFFF)))


def test_batch_17(h):
    # Exercise the two projection branches and modes which only refresh shared
    # renderer parameters. These are the actual scalar and register classes
    # used by the DOL callers; finite, nondegenerate clipping ranges avoid
    # undefined divide-by-zero inputs in the original PowerPC routine.
    cases = (
        (0, 0, 1.0471976, 0.1, 1000.0),
        (0, 1, 0.7853982, 0.25, 500.0),
        (1, 0, 0.9, 0.5, 1500.0),
        (1, 1, 1.2, 1.0, 2000.0),
        (2, 0, 1.0, 0.25, 300.0),
        (3, 1, 1.0, 0.5, 600.0),
    )
    # This DOL wrapper stores the current renderer state and enters the shared
    # projection builder in mode 2 with the same preset in FPR1-FPR3.
    for state in (BASE + 0x100, BASE + 0x200, 0, 0xFFFFFFFF):
        h.fixture()
        h.u32(0x801F9330, BASE + 0x400)
        h.put(BASE + 0x428, struct.pack(">f", 10.0))
        h.put(BASE + 0x438, struct.pack(">f", 30.0))
        h.u32(0x801887C8, 0xDEADBEEF)
        h.check("func_800B6DC8", state, label=f"render_state={state:#x}")
    for mode, flags, fov, near_z, far_z in cases:
        h.fixture()
        h.u32(0x801F9330, BASE + 0x400)
        h.put(BASE + 0x428, struct.pack(">f", 10.0))
        h.put(BASE + 0x438, struct.pack(">f", 30.0))
        h.check("PSR_SetProjectionMatrices", mode, flags,
                floats=(fov, near_z, far_z), label=f"mode={mode}, flags={flags}")


def main():
    begin_report(REPORT)
    provenance = [ROOT / path for path in (
        "baserom.dol", "research/engine_candidates.cpp", "include/types.h",
        "research/engine.ld", "tools/verify_engine.py", "tools/ppc_harness.py", "tools/dol.py",
        "tools/engine_paired_memory.py",
    )] + registries()
    before = {str(p.relative_to(ROOT)).replace("\\", "/"): digest(p) for p in provenance}
    if hashlib.sha1((ROOT / "baserom.dol").read_bytes()).hexdigest() != "a88f43e9a1ca1e2c09ad48f106d9341825ac54ab":
        raise ValueError("Wrong original DOL revision")
    try:
        paired_probe_results = paired_memory_self_test()
        elf, commands, versions = compile_engine()
        registry = rows()
        h = Harness(Dol(ROOT / "baserom.dol"), elf, registry)
        test_batch_01(h)
        test_batch_02(h)
        test_batch_03(h)
        test_batch_04(h)
        test_batch_05(h)
        test_batch_06(h)
        test_batch_07(h)
        test_batch_08(h)
        test_batch_09(h)
        test_batch_10(h)
        test_batch_11(h)
        test_batch_12(h)
        test_batch_13(h)
        test_batch_14(h)
        test_batch_15(h)
        test_batch_16(h)
        test_batch_17(h)
        if not all(h.calls.values()):
            raise AssertionError("At least one registered engine function was not tested")
        for relative, sha in before.items():
            if digest(ROOT / relative) != sha:
                raise AssertionError(f"Input changed during verification: {relative}")
        before.update({str(p.relative_to(ROOT)).replace("\\", "/"): digest(p) for p in
                       (elf, elf.with_suffix(".o"))})
        result = {
            "status": "passed", "function_count": len(h.calls), "total_calls": sum(h.calls.values()),
            "per_function": h.calls, "functions": registry, "sha256": before,
            "commands": commands, "tool_versions": versions,
            "register_mismatches": 0, "ram_mismatches": 0, "mmio_trace_mismatches": 0,
            "callback_trace_mismatches": 0,
            "msr_mismatches": 0,
            "paired_memory_model": paired_probe_results,
            "original_paired_instruction_counts": {n: c for n, c in h.paired_counts.items() if c},
            "original_runtime_dependencies_executed": {
                "memset": "0x80082874 (GXInitTexObj)",
                "cosf": "0x800813EC (original spotlight math dependency)",
                "__cvt_fp2unsigned": "0x8007FF04 (original display-scale/fog conversion dependency)",
                "default_texture_region_callback": "0x800A8F64 (unmodified DOL code)",
                "default_palette_region_callback": "0x800A9060 (unmodified DOL code)",
            },
            "method": "Pristine original DOL vs newly compiled PowerPC source, no renderer stubs",
            "comparison_scope": "Defined returns (f32 bits or r3), ABI preserved GPR/FPR/CR and final MSR, all non-stack write footprints and final bytes, ordered volatile MMIO trace, original callback arguments/order",
            "limits": "Deterministic fixtures; scratch registers, FPSCR exception flags and private ABI stack spills excluded. Colour/frame float-to-integer conversions tested within signed-32 domain. Texture cache even-size enum tested in defined 0..2 domain; invalid values use an undefined original scratch register. Restricted paired-memory model only: QR0 W=0 unquantized non-updating psq_l/psq_st in audited GX kernels, finite normal floats and signed zero. New light/LOD/fog fixtures use finite floats; minification filter lookup is tested for enum 0..5. Copy scaling/search tests require nonzero quantized scale; scale-search fixtures use positive source/target heights and reachable targets up to 1024. Original divwu behavior at zero and nonterminating search inputs are outside the verified domain. Interrupt tests vary EE, ME and RI with FP enabled; final MSR is compared on all calls. Quad-queue fixtures retain available capacity; diagnostic overflow calls remain original runtime dependencies and are not covered. Character mip-size wrapper tests use nonnegative dimensions. No paired arithmetic, other GQR modes, denormals/NaNs/infinities in modeled paired copies, privileged barriers, hardware timing or full-game/matching claim.",
        }
        REPORT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
        print(json.dumps({k: result[k] for k in ("status", "function_count", "total_calls", "per_function")}, indent=2))
    except Exception as error:
        REPORT.write_text(json.dumps({"status": "failed", "error": str(error)}, indent=2) + "\n")
        raise


if __name__ == "__main__":
    main()
