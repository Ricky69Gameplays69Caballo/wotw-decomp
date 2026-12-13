"""Debugger EXI handler tests (0x800804A0 / 0x80080548): pending flag 0x801ED394, receive buffer 0x801ED3A0 (first
packet word at +8), busy flag 0x80183CF0 and the callback 0x80183CF4 (none, or the 1-argument test stub)."""


def setup(rng, S):
    return [(0x801ED394, rng.choice([0, 1, 1])), (0x801ED3A8, rng.randrange(1 << 32)), (0x801ED3A0, rng.randrange(1 << 32)),
            (0x80183CF0, rng.choice([0, 1])), (0x80183CF4, rng.choice([0, 0x80003108]))]
