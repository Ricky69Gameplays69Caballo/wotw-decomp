"""Team setup screen tests (0x8001EA6C / 0x8001EC98 / 0x8001ECD8): screen at S+0x100 (warning id +0x6454, mode
+0xAC 0..3 / 0xFF, panel types 0..6 at +0x2F28 + i * 0x90 and chosen teams 0..3 at +0x3398 + i * 0x90), MGR =
S+0x8000 with the front end at S+0x20000 (random member records, flags +0x5CC / +0x5D0)."""


def setup(rng, S):
    C, M, FE = S + 0x100, S + 0x8000, S + 0x20000
    p = [(0x801A5B44, M), (M + 0x518, FE), (C + 0x6454, rng.choice([0, 0, 0, 1, 2])),
         (C + 0xAC, rng.choice([0, 1, 2, 3, 0xFF]) << 24),
         (FE + 0x5CC, rng.choice([0, 1])), (FE + 0x5D0, rng.choice([0, 1]))]
    for i in range(4):
        p.append((C + 0x2F28 + i * 0x90, rng.choice([0, 0, 1, 2, 2, 3, 4, 5, 6]) << 24))
        p.append((C + 0x3398 + i * 0x90, rng.choice([0, 1, 2, 3, 0, 0]) << 24))
    for o in range(0x560, 0x5C0, 4):
        p.append((FE + o, rng.getrandbits(32)))
    return p
