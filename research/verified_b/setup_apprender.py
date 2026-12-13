"""APP_Render tests: application mode 0..8 / 0xFF, splash timer near its limit, MGR = S+0x1000 with 0..4 players whose
model lists (counts at +1 / +3, pointers at +8 / +0x14) point at writable models, player states 0 / 2 / 4 / 9, a
front-end object (S+0x3000) with the play flag at +0x5CC and arena state at +0x5BD, and an optional camera object
with a vtable whose method is the stub at 0x80003100."""


def setup(rng, S):
    M = S + 0x1000
    p = [(0x80194BB8, rng.choice([0, 1, 2, 3, 4, 5, 6, 7, 7, 7, 8, 0xFF]) << 16),
         (0x800FCC8C, rng.choice([0, 0xB2, 0xB3, 0xB4, 0xFF]) << 24),
         (0x801A5B44, M), (M + 0x518, S + 0x3000),
         (S + 0x3000 + 0x5CC, rng.choice([0, 1])), (S + 0x3000 + 0x5BC, rng.choice([0, 1, 3, 7, 0xB]) << 16),
         (M + 0x2D8CC, rng.choice([0, 1, 1])), (M + 0x2D874, rng.randrange(0, 5) << 16)]
    for i in range(4):
        rec = M + 0x2D520 + i * 0x38
        p.append((rec, (rng.randrange(0, 4) << 16) | rng.randrange(0, 5)))
        for k in range(8):
            p.append((rec + 8 + 4 * k, S + 0x20000 + rng.randrange(0, 0x40) * 0x700))
        p.append((rec + 0x24, rng.choice([0, 2, 4, 9]) << 16))
    if rng.random() < 0.7:
        p += [(M + 0x2D880, S + 0x4000), (S + 0x4000, S + 0x4100),
              (S + 0x4140, rng.choice([0, 4, 0xFFF0]) << 16), (S + 0x4144, 0x80003100)]
    else:
        p.append((M + 0x2D880, 0))
    return p
