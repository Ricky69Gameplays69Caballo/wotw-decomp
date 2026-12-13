"""Team panel tests (0x80021178 / 0x80021604): screen at S+0x100 with mode 0..3, cursor columns 0..3 per pad,
panel types 0..6 / 0xFF and teams 0..3 / 0xFF; MGR = S+0x8000."""


def setup(rng, S):
    C = S + 0x100
    p = [(0x801A5B44, S + 0x8000), (C + 0xAC, rng.choice([0, 1, 2, 2, 2, 3]) << 24)]
    for i in range(4):
        p += [(C + 0x641C + 4 * i, rng.randrange(4)),
              (C + 0x2F28 + i * 0x90, rng.choice([0, 1, 2, 3, 4, 5, 6, 0xFF]) << 24),
              (C + 0x3398 + i * 0x90, rng.choice([0, 1, 2, 3, 0xFF]) << 24)]
    return p
