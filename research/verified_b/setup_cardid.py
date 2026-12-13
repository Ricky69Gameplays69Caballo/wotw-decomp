"""A memory-card ID block (CARDID, 0x200 bytes at S+0x1000) consistent with a flash ID at S+0x5000, so VerifyID can pass or fail at each check."""
import os
import struct

CARDS = 0x801EF950


def _s64(v):
    v &= (1 << 64) - 1
    return v - (1 << 64) if v >> 63 else v


def setup(rng, S):
    chan = int(os.environ.get("CARDCHAN", "0"))
    card = CARDS + 0x110 * chan
    ident = bytearray(rng.randbytes(0x200))
    flash = rng.randbytes(24)
    size = rng.choice([4, 8, 16, 0x10])
    struct.pack_into(">HH", ident, 0x20, 0 if rng.random() < 0.9 else 1, size)
    struct.pack_into(">H", ident, 0x24, rng.choice([0, 0, 1]))
    rand = _s64(struct.unpack_from(">Q", ident, 0xC)[0])
    for i in range(12):                                          # the serial bytes that VerifyID expects
        rand = _s64(rand * 1103515245 + 12345) >> 16
        ident[i] = (flash[chan * 12 + i] + (rand & 0xFFFFFFFF)) & 0xFF
        rand = (_s64(rand * 1103515245 + 12345) >> 16) & 0x7FFF
    if rng.random() < 0.15: ident[rng.randrange(12)] ^= 0x40     # wrong serial
    c = ci = 0
    for i in range(0, 0x1FC, 2):
        v = struct.unpack_from(">H", ident, i)[0]
        c = (c + v) & 0xFFFF
        ci = (ci + (~v & 0xFFFF)) & 0xFFFF
    if c == 0xFFFF: c = 0
    if ci == 0xFFFF: ci = 0
    if rng.random() < 0.9: struct.pack_into(">HH", ident, 0x1FC, c, ci)
    p = [(S + 0x1000 + i, struct.unpack_from(">I", ident, i)[0]) for i in range(0, 0x200, 4)]
    fl = flash + bytes(8)
    p += [(S + 0x5000 + i, struct.unpack_from(">I", fl, i)[0]) for i in range(0, 32, 4)]
    p += [(card + 0x80, S + 0x1000), (card + 8, size << 16), (S + 0x20, card)]
    return p

