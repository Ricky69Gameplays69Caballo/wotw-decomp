"""Ship state step tests (0x80073F58): event at S+0x100 with the finished flag +0xBB4, hold flag +0xBAC and phase
byte +0xBC0 in 0..5."""


def setup(rng, S):
    C = S + 0x100
    return [(C + 0xBB4, rng.choice([0, 0, 0, 1])), (C + 0xBAC, rng.choice([0, 1])), (C + 0xBC0, rng.randrange(6) << 24)]
