"""Time-facet table setup tests: 43 SGI strings at S+0x100 (16 bytes each, through +0x2B0), each over its own 0x40-byte
slot at S+0x1000 + 0x40*i with 0 / 2 characters already present and a capacity end of +1 / +3 / +0x30."""


def setup(rng, S):
    out = []
    for i in range(0x2B0 // 16):
        b = S + 0x1000 + 0x40 * i
        out += [(S + 0x100 + 16 * i, b), (S + 0x104 + 16 * i, b + rng.choice([0, 2])),
                (S + 0x108 + 16 * i, rng.getrandbits(32)), (S + 0x10C + 16 * i, b + rng.choice([1, 3, 0x30]))]
    return out
