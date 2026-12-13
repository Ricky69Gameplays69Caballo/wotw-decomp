"""CARD command tests: both CARDControl blocks at 0x801EF950 (0x110 each) with random address (+0xB0), latency
(+0x14), work area (+0x80) and buffer (+0xB4)."""


def setup(rng, S):
    p = []
    for c in range(2):
        b = 0x801EF950 + c * 0x110
        p += [(b + 0xB0, rng.randrange(1 << 32)), (b + 0x14, rng.randrange(0x400)), (b + 0x80, S + 0x1000 * (c + 1)),
              (b + 0xB4, S + 0x4000), (b + 0xC8, 0x80003100), (b + 0xCC, 0x80003104)]
    return p
