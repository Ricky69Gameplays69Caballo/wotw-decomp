"""Sound system setup tests: ARAM base / size words 0x80259734 / 0x80259738, sound-up flag 0x80259730, loading
suspended flag 0x80204970; a bank header at S+0x100 with random offsets (+0x10 / +0x14) and a name at S+0x300."""


def setup(rng, S):
    p = [(0x80259734, rng.randrange(1 << 24)), (0x80259738, rng.randrange(1 << 24)), (0x80259730, rng.choice([0, 1, 1])),
         (0x80204970, rng.choice([0, 1])), (S + 0x110, rng.randrange(0x1000)), (S + 0x114, rng.randrange(0x1000)),
         (S + 0x300, 0x42414E4B), (S + 0x304, 0x30310000)]
    return p


def args(rng):
    return rng.choice([0x81600100, 0x81600100, 0])

