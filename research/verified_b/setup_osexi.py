"""EXI tests: the three EXIControl blocks at 0x801EE120 (0x40 each) with random callbacks (+0, +4) and state bits
(+0xC: DMA / IMM / SELECTED / LOCKED)."""


def setup(rng, S):
    p = []
    for c in range(3):
        b = 0x801EE120 + c * 0x40
        p += [(b, rng.choice([0, 0x80003100])), (b + 4, rng.choice([0, 0x80003104])),
              (b + 0xC, rng.choice([0, 4, 4, 5, 6, 0x10, 0x14, 0x1C, rng.randrange(0x20)]))]
    return p
