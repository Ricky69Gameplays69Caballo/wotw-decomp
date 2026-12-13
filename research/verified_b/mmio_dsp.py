"""Minimal DSP/AI interface model for the OS audio-system tests: status waits complete immediately, the DSP mailbox reports 'free' once then 'ready'."""


class Device:
    def __init__(self):
        self.regs = {}
        self.mail_reads = 0

    def read(self, addr, size):
        off = addr - 0xCC005000
        if off == 0x0A:                                   # DSPCR: reset done, ARAM DMA done, no interrupt pending
            return (self.regs.get(off, 0) & ~0x0401) | 0x20
        if off == 0x04:                                   # DSP->CPU mailbox high: first poll 'free', later 'ready'
            self.mail_reads += 1
            return 0 if self.mail_reads == 1 else 0x8000
        return self.regs.get(off, 0)

    def write(self, addr, size, value):
        self.regs[addr - 0xCC005000] = value
