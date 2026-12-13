"""Cabin stop tests (0x8006A14C): event at S+0x100 (effect bytes, sound flag), MGR = S+0x8000 with 0..4 players and
random push flags."""


def setup(rng, S):
    C, M = S + 0x100, S + 0x8000
    p = [(0x801A5B44, M), (C + 0x310, (rng.choice([0xC7, 3]) << 24) | (rng.choice([0xC7, 5]) << 16)),
         (C + 0xC0C, rng.choice([0, 1])), (M + 0x2D874, rng.randrange(5) << 24)]
    for k in range(4):
        p.append((M + k * 0xB400 + 0xB8A8, rng.choice([0, 1])))
    return p
