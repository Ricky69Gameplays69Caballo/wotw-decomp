"""__timepunct ctor / dtor tests: an object S+0x200 whose 45 string records (0x2D0 bytes) hold null or small / large
storage ranges; EH context S+0x700 with a valid chain."""


def setup(rng, S):
    out = []
    for k in range(45):
        a = S + 0x200 + k * 16
        p = rng.choice([0, S + 0x1000 + k * 0x100])
        out += [(a, p), (a + 0xC, p + rng.choice([0x10, 0x80, 0x81, 0x100]))]
    out += [(S + 0x704, S + 0x710), (S + 0x714, rng.getrandbits(32))]
    return out
