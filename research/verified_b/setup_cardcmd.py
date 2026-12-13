"""CARD bios tests: the two CARDControl blocks at 0x801EF950 (0x110 each) with attached flag (+0) and pending
command callback (+0xCC: none or the 2-argument test stub)."""


def setup(rng, S):
    p = []
    for c in range(2):
        b = 0x801EF950 + c * 0x110
        p += [(b, rng.choice([0, 1, 1])), (b + 0xCC, rng.choice([0, 0x80003100]))]
    return p


def args(rng):
    return rng.choice([0x801EFA30, 0x801EFB40, 0x801EFC50, 0])

