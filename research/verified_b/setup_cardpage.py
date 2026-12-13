"""CARD page tests: both CARDControl blocks at 0x801EF950 (0x110 each) with attached flag, latency (+0x14), work
area (+0x80), segment count (+0xAC, 0..3), address / buffer / offset (+0xB0 / +0xB4 / +0xB8) and the API / user
callbacks (+0xD0 / +0xD4)."""


def setup(rng, S):
    p = []
    for c in range(2):
        b = 0x801EF950 + c * 0x110
        p += [(b, rng.choice([0, 1, 1])), (b + 0x14, rng.randrange(0x400)), (b + 0x80, S + 0x1000),
              (b + 0xAC, rng.randrange(4)), (b + 0xB0, rng.randrange(1 << 32)), (b + 0xB4, S + 0x2000),
              (b + 0xB8, rng.randrange(0x1000)), (b + 0xD0, rng.choice([0, 0x80003104])), (b + 0xD4, rng.choice([0, 0x80003100]))]
    return p
