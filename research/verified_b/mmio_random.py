"""Generic MMIO model: reads return deterministic pseudo-random bits (seeded by test case, register and read count) so that status-dependent paths are exercised;
writes are remembered and logged by the harness. Identical for the original and the candidate run of a case."""
import zlib

case = 0


class Device:
    def __init__(self):
        self.counts = {}
        self.stored = {}

    def read(self, addr, size):
        n = self.counts.get(addr, 0)
        self.counts[addr] = n + 1
        h = zlib.crc32(("%d:%x:%d" % (case, addr, n)).encode())
        h = (h * 0x9E3779B1 ^ (h >> 5)) & 0xFFFFFFFF
        return h

    def write(self, addr, size, value):
        self.stored[addr] = value
