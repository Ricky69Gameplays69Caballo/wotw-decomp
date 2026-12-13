"""messages facet tests: a facet at S+0x200 whose implementation pointer (+0x14) is null or S+0x300; the
implementation's vtable (+4) S+0x340 has slots +0x08 / +0x10 / +0x18 / +0x20 on stubs; its active word (+0) varies;
EH context S+0x700 with a valid chain."""


def setup(rng, S):
    out = [(S + 0x200 + k, rng.getrandbits(32)) for k in range(0, 0x20, 4)]
    out += [(S + 0x214, rng.choice([S + 0x300, S + 0x300, 0])), (S + 0x300, rng.choice([0, 1, 7])), (S + 0x304, S + 0x340)]
    for slot, fn in ((8, 0x80091AEC), (0x10, 0x80091B68), (0x18, 0x80091C04), (0x20, 0x80091D44)):
        out += [(S + 0x340 + slot, (rng.choice([0, 4]) & 0xFFFF) << 16), (S + 0x344 + slot, fn)]
    out += [(S + 0x704, S + 0x710), (S + 0x714, rng.getrandbits(32))]
    return out
