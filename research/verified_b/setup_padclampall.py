"""PADClamp tests: four PADStatus records (0xC bytes) at S+0x100 with random sticks, triggers around the clamp
limits and the error byte (+0xA) mostly 0."""


def setup(rng, S):
    p = []
    for i in range(4):
        b = S + 0x100 + i * 0xC
        t = lambda: rng.choice([0, 10, 15, 16, 100, 179, 180, 181, 255, rng.randrange(256)])
        p += [(b, rng.randrange(1 << 32)), (b + 4, (rng.randrange(1 << 16) << 16) | (t() << 8) | t()),
              (b + 8, (rng.randrange(1 << 16) << 16) | (rng.choice([0, 0, 0, 0xFF, 0xFD]) << 8))]
    return p
