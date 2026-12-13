"""Linked list of 0..3 thread records (next pointer at +0x2FC) hanging off the active-thread head at 0x800000DC; error table cleared."""


def setup(rng, S):
    n = rng.choice([0, 1, 2, 3])
    addrs = [S + 0x2000 + 0x400 * i for i in range(n)]
    p = [(0x800000DC, addrs[0] if n else 0)]
    for i, a in enumerate(addrs):
        p.append((a + 0x2FC, addrs[i + 1] if i + 1 < n else 0))
        p.append((a + 0x1A0, rng.choice([0, 0x00010000, 1, 0x00010001])))      # high halfword unused; low = state at +0x1A2
    return p
