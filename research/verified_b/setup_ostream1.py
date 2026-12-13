"""ostream ctor / dtor tests: an object S+0x200 whose base pointer (+0) is S+0x204 or S+0x300 / S+0x208 (an ios area
with random words); EH context S+0x700 with a valid chain."""


def setup(rng, S):
    out = [(S + 0x200, rng.choice([S + 0x204, S + 0x208, S + 0x300, S + 0x300]))]
    out += [(S + 0x204 + k, rng.getrandbits(32)) for k in range(0, 0x60, 4)]
    out += [(S + 0x300 + k, rng.getrandbits(32)) for k in range(0, 0x60, 4)]
    out += [(S + 0x704, S + 0x710), (S + 0x714, rng.getrandbits(32))]
    return out
