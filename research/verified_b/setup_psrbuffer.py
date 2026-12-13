"""Double buffer for func_800C6E38: object S+0x100 (+0x54 / +0x58 -> S+0x1000 / S+0x9000, selector +0x64), both
32 KB buffers zeroed with a few used / half-used 8-byte records, including the first, second and last."""


def setup(rng, S):
    p = [(S + 0x100 + 0x54, S + 0x1000), (S + 0x100 + 0x58, S + 0x9000), (S + 0x100 + 0x64, rng.choice([0, 1]))]
    for b in (S + 0x1000, S + 0x9000):
        p += [(b + k, 0) for k in range(0, 0x8000, 4)]
        for _ in range(rng.choice([0, 1, 2])):
            p.append((b + 8 * rng.randrange(0x1000), rng.choice([0x01010000, 0x01000000, 0x00010000, 0xFFFF0000])))
        for off, chance in ((0x7FF8, 0.2), (8, 0.2), (0, 0.1)):
            if rng.random() < chance:
                p.append((b + off, 0x01010000))
    return p
