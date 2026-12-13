"""Banquet / Hell event tests: event object at S+0x100 (camera effect bytes 0xC7 or held, animation list count 0..2
at +8 with records at S+0x3000), MGR = S+0x8000 with 0..4 players whose push flag (+0xB8A8 of each 0xB400 record)
is random."""


def setup(rng, S):
    C, M = S + 0x100, S + 0x8000
    p = [(0x801A5B44, M), (C + 0x30CC, (rng.choice([0xC7, 3]) << 24) | (rng.choice([0xC7, 5]) << 16)),
         (C + 8, rng.randrange(3)), (C + 0x14, S + 0x3000), (M + 0x2D874, rng.randrange(5) << 24)]
    for k in range(4):
        p.append((C + 0x38 + k * 0x18, rng.choice([0xC7, 0xC7, 2]) << 24))
        p.append((M + k * 0xB400 + 0xB8A8, rng.choice([0, 1])))
    return p
