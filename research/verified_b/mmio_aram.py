"""ARAM DMA model for __ARChecksize: DSP/AR registers at 0xCC005000 are plain storage, except the mailbox/ARAM-mode
status 0x5016 (bit 0 always set: ARAM initialised) and the DSP control 0x500A (DMA-busy bit 0x200 always clear).
Writing the DMA count-low register 0x502A performs the transfer between main RAM (through the harness' Unicorn handle)
and a simulated ARAM: 16 MB internal at 0..0xFFFFFF plus, per test case, no expansion (reads return 0, writes vanish)
or an expansion whose address is masked (0x1FFFFF / 0x3FFFFF / 0x1FFFDFF / 0x1BFFFFF / 0x1FFFFFF) so each aliasing
probe of the size check succeeds in some case. Untouched ARAM reads a hash of its address. Each transfer is logged as
("DMA", dir, aram_addr, len, data); main-RAM addresses written to the address registers are logged without their low
half when they point into the stack (frame layout differs between the original and the candidate)."""
import zlib

case = 0
MASKS = [None, 0x1FFFFF, 0x3FFFFF, 0x1FFFDFF, 0x1BFFFFF, 0x1FFFFFF]


class Device:
    def __init__(self):
        self.reg = {}
        self.aram = {}
        self.mask = MASKS[case % len(MASKS)]

    def logval(self, addr, size, value):
        if addr == 0xCC005022 and self.reg.get(0xCC005020, 0) & 0x3FF == 0x1FF:
            return "STKLO"
        return value

    def _phys(self, a):
        if a < 0x1000000:
            return a
        if self.mask is None:
            return None
        return 0x1000000 + ((a - 0x1000000) & self.mask)

    def _rd_aram(self, a):
        p = self._phys(a)
        if p is None:
            return 0
        if p in self.aram:
            return self.aram[p]
        return zlib.crc32(p.to_bytes(4, "big")) & 0xFF

    def read(self, addr, size):
        if addr == 0xCC005016:
            return self.reg.get(addr, 0) | 1
        if addr == 0xCC00500A:
            return self.reg.get(addr, 0) & ~0x200
        return self.reg.get(addr, 0)

    def write(self, addr, size, value):
        self.reg[addr] = value
        if addr != 0xCC00502A:
            return
        mm = 0x80000000 | ((self.reg.get(0xCC005020, 0) & 0x3FF) << 16) | (self.reg.get(0xCC005022, 0) & 0xFFE0)
        ar = ((self.reg.get(0xCC005024, 0) & 0x3FF) << 16) | (self.reg.get(0xCC005026, 0) & 0xFFE0)
        cnth = self.reg.get(0xCC005028, 0)
        n = ((cnth & 0x3FF) << 16) | (value & 0xFFE0)
        read = bool(cnth & 0x8000)
        if read:
            data = bytes(self._rd_aram(ar + i) for i in range(n))
            self.uc.mem_write(mm, data)
        else:
            data = bytes(self.uc.mem_read(mm, n))
            for i in range(n):
                p = self._phys(ar + i)
                if p is not None:
                    self.aram[p] = data[i]
        self.calls.append(("DMA", "R" if read else "W", ar, n, data.hex()))
