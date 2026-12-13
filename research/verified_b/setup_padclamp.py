"""ClampCircle tests: stick bytes at S+0x100 (x) and S+0x200 (y), anywhere in -128..127, mostly near the axes / rim."""


def setup(rng, S):
    v = lambda: rng.choice([rng.randrange(-128, 128), rng.randrange(-20, 21), rng.choice([-128, 127, 0, 1, -1])]) & 0xFF
    return [(S + 0x100, v() << 24), (S + 0x200, v() << 24)]
