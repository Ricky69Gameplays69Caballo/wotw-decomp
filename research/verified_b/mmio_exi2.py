"""EXI channel 2 model for the debugger transfer helpers: the control register (0xCC006834) stays busy for a few
polls after a transfer starts; the data register (0xCC006838) returns a fixed reply once the transfer completes."""


class Device:
    def __init__(self):
        self.regs = {0x6838: 0xA5123456}
        self.busy = 3

    def read(self, addr, size):
        off = addr - 0xCC000000
        if off == 0x6834:
            if self.busy > 0:
                self.busy -= 1
                return self.regs.get(off, 0) | 1
            return self.regs.get(off, 0) & ~1
        return self.regs.get(off, 0)

    def write(self, addr, size, value):
        off = addr - 0xCC000000
        self.regs[off] = value
        if off == 0x6834 and value & 1:
            self.busy = 3
        if off == 0x6838:
            self.regs[off] = value ^ 0xA5000000
