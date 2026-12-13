"""AI register model for __AI_SRC_INIT: the sample counter (0xCC006C08) advances by one on every read, so each
"wait for the next sample" loop ends after one extra poll; every other register simply holds what was written
(the control register starts with random-looking bits)."""


class Device:
    def __init__(self):
        self.regs = {0x6C00: 0x5A, 0x6C04: 0x3030}
        self.count = 0x100

    def read(self, addr, size):
        off = addr - 0xCC000000
        if off == 0x6C08:
            self.count += 1
            return self.count
        return self.regs.get(off, 0)

    def write(self, addr, size, value):
        self.regs[addr - 0xCC000000] = value
