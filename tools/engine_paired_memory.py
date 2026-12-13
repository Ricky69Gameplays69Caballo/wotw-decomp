"""Restricted Gekko psq_l/psq_st adapter for audited GX memory-copy kernels.

Only QR0 unquantized paired loads/stores (W=0, no base update) are admitted.
No paired arithmetic, exceptional values, denormals, SPRs or barriers are emulated.
Instruction semantics reference (not copied implementation): Dolphin interpreter,
Source/Core/Core/PowerPC/Interpreter/Interpreter_LoadStorePaired.cpp.
"""
import struct
from unicorn import UC_HOOK_CODE
from unicorn.ppc_const import UC_PPC_REG_0, UC_PPC_REG_FPR0, UC_PPC_REG_PC

# Audited GX kernels only. Unknown paired instructions still fault in Unicorn.
RANGES = ((0x800A6D78, 0x800A6DF4), (0x800A8A70, 0x800A8C40),
          (0x800A8C74, 0x800A8D28))


def decode(word):
    opcode = word >> 26
    if opcode not in (56, 60):
        raise ValueError("Not psq_l/psq_st")
    if (word >> 12) & 15:
        raise ValueError("Only W=0, QR0 supported")
    offset = word & 4095
    if offset & 2048:
        offset -= 4096
    return opcode == 56, (word >> 21) & 31, (word >> 16) & 31, offset


def finite_normal_or_zero(bits):
    exponent = (bits >> 23) & 255
    return exponent not in (0, 255) or (bits & 0x7FFFFFFF) == 0


class PairedMemory:
    def __init__(self, machine, dol):
        self.machine = machine
        self.pairs = {}
        self.count = 0
        self.instructions = {}
        for start, end in RANGES:
            for address in range(start, end, 4):
                word = int.from_bytes(dol.read(address, 4), "big")
                if word >> 26 in (56, 60):
                    self.instructions[address] = decode(word)
                    machine.cpu.hook_add(UC_HOOK_CODE, self.execute, begin=address, end=address)

    def reset(self):
        self.pairs.clear()
        self.count = 0

    def execute(self, cpu, address, size, user):
        load, register, base, offset = self.instructions[address]
        effective = ((cpu.reg_read(UC_PPC_REG_0 + base) if base else 0) + offset) & 0xFFFFFFFF
        if load:
            data = bytes(cpu.mem_read(effective, 8))
            words = struct.unpack(">II", data)
            if not all(finite_normal_or_zero(v) for v in words):
                raise AssertionError("Paired memory fixture outside finite normal/zero domain")
            first = struct.unpack(">Q", struct.pack(">d", struct.unpack(">f", data[:4])[0]))[0]
            cpu.reg_write(UC_PPC_REG_FPR0 + register, first)
            self.pairs[register] = (data, first)
            self.machine.on_read(cpu, 0, effective, 8, 0, None) if 0xCC000000 <= effective < 0xCC010000 else None
        else:
            if register not in self.pairs:
                raise AssertionError("Paired store without an audited paired load")
            data, first = self.pairs[register]
            if cpu.reg_read(UC_PPC_REG_FPR0 + register) != first:
                raise AssertionError("Scalar modification of paired value is unsupported")
            # Host API writes bypass Unicorn access hooks, so report the exact
            # eight-byte architectural store before updating memory.
            self.machine.on_write(cpu, 0, effective, 8, int.from_bytes(data, "big"), None)
            cpu.mem_write(effective, data)
        self.count += 1
        cpu.reg_write(UC_PPC_REG_PC, address + 4)


def self_test():
    """Independent synthetic instruction probes with literal expected bytes."""
    from unicorn import Uc, UC_ARCH_PPC, UC_MODE_32, UC_MODE_BIG_ENDIAN
    from unicorn.ppc_const import UC_PPC_REG_LR, UC_PPC_REG_MSR
    for word, expected in ((0xE0430008, (True, 2, 3, 8)),
                           (0xF0240FF8, (False, 1, 4, -8)),
                           (0xE0000000, (True, 0, 0, 0))):
        assert decode(word) == expected
    for word in (0xE0431000, 0xE0438000, 0xF0437000, 0x60000000):
        try:
            decode(word)
        except ValueError:
            pass
        else:
            raise AssertionError("Unsupported instruction accepted")
    probes = ((0x00000000, 0x80000000), (0x3F800000, 0xBF800000),
              (0x00800000, 0x80800000), (0x7F7FFFFF, 0xFF7FFFFF),
              (0x3EAAAAAB, 0x41200000))
    for left, right in probes:
        class Probe:
            def __init__(self):
                self.cpu = Uc(UC_ARCH_PPC, UC_MODE_32 | UC_MODE_BIG_ENDIAN)
                self.cpu.mem_map(0x1000, 0x3000)
                self.writes = []
            def on_write(self, cpu, access, address, size, value, user):
                self.writes.append((address, size, value))
            def on_read(self, *args):
                raise AssertionError("Unexpected MMIO read")
        machine = Probe()
        adapter = PairedMemory.__new__(PairedMemory)
        adapter.machine = machine
        adapter.pairs = {}
        adapter.count = 0
        # psq_l f7,-8(r3); psq_st f7,8(r4); blr
        code = (0xE0E30FF8, 0xF0E40008, 0x4E800020)
        adapter.instructions = {0x1000: decode(code[0]), 0x1004: decode(code[1])}
        cpu = machine.cpu
        cpu.mem_write(0x1000, struct.pack(">III", *code))
        payload = struct.pack(">II", left, right)
        cpu.mem_write(0x2000, payload)
        cpu.mem_write(0x2028, b"guard!!!")
        cpu.reg_write(UC_PPC_REG_0 + 3, 0x2008)
        cpu.reg_write(UC_PPC_REG_0 + 4, 0x2020)
        cpu.reg_write(UC_PPC_REG_LR, 0x100C)
        cpu.reg_write(UC_PPC_REG_MSR, 0x2000)
        for address in adapter.instructions:
            cpu.hook_add(UC_HOOK_CODE, adapter.execute, begin=address, end=address)
        cpu.emu_start(0x1000, 0x100C, count=8)
        assert bytes(cpu.mem_read(0x2028, 8)) == payload
        assert machine.writes == [(0x2028, 8, (left << 32) | right)]
        assert adapter.count == 2
        assert cpu.reg_read(UC_PPC_REG_0 + 3) == 0x2008
        assert cpu.reg_read(UC_PPC_REG_0 + 4) == 0x2020
    assert not finite_normal_or_zero(1)
    assert not finite_normal_or_zero(0x7F800000)
    assert not finite_normal_or_zero(0x7FC00000)
    return {"decode_cases": 7, "instruction_probes": len(probes),
            "scope": "QR0 W=0 non-updating paired float copies; finite normals and signed zero"}
