"""Stable MMIO model: every register reads a value fixed per (test case, address), so read-until-stable loops on
16-bit counter halves terminate; writes are logged by the harness."""
import zlib

case = 0


class Device:
    def read(self, addr, size):
        h = zlib.crc32(("%d:%x" % (case, addr)).encode())
        return (h * 0x9E3779B1 ^ (h >> 5)) & 0xFFFFFFFF

    def write(self, addr, size, value):
        pass
