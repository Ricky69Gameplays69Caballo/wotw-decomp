"""ios_base tests: an ios_base at S+0x100 (random words, callback array +0x20 -> S+0x300 holding {stub fn, index}
pairs, count +0x28 0..3, exception mask +0x10 0 / 1 / 6 / 7, vector +0x44 null or S+0x800 with 0x20 / 0x81 bytes of
capacity), EH context S+0x700 with a valid chain record, _impure_ptr (SDA 0x802594CC) -> S+0x600."""


def setup(rng, S):
    s = S + 0x100
    out = [(s + k, rng.getrandbits(32)) for k in range(0, 0x60, 4)]
    p = rng.choice([0, S + 0x800])
    out += [(s + 0x20, S + 0x300), (s + 0x28, rng.randrange(4)), (s + 0x10, rng.choice([0, 1, 6, 7])),
            (s + 0x44, p), (s + 0x50, p + rng.choice([0x20, 0x81]) if p else rng.getrandbits(32)),
            (S + 0x704, S + 0x710), (S + 0x714, rng.getrandbits(32)), (0x802594CC, S + 0x600),
            (S + 0x60C, rng.getrandbits(32))]
    for k in range(4):
        out += [(S + 0x300 + 8 * k, 0x80091AEC), (S + 0x304 + 8 * k, rng.getrandbits(32))]
    return out


def args(rng):
    return rng.choice([0, 0x81600A00])

