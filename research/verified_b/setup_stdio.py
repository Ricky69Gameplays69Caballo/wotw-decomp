"""newlib FILE tests: a FILE at S+0x200 with a buffer around S+0x500, optional _ub pushback area, _seek / _close hooks
on stubs (0x80091D44 / 0x80091C04) or null, _data null or the reent S+0x600 (also _impure_ptr 0x802594CC), malloc /
free hooks 0x80259870 / 0x80259874 on stubs (0x80091AEC / 0x80091B68) or null. args(rng): null or a buffer S+0x800."""

S0 = 0x81600000


def args(rng):
    return rng.choice([0, S0 + 0x800])


def setup(rng, S):
    out = [(S + 0x500 + k, rng.getrandbits(32)) for k in range(0, 0x40, 4)]
    flags = 0
    for bit in (1, 2, 4, 8, 0x10, 0x20, 0x80, 0x1000):
        if rng.random() < 0.4:
            flags |= bit
    if rng.random() < 0.1:
        flags = 0
    base = rng.choice([S + 0x500, S + 0x500, 0])
    out += [(S + 0x200, S + 0x500 + rng.randrange(0, 0x20)), (S + 0x204, rng.choice([rng.randrange(-2, 16) & 0xFFFFFFFF, 0, 1])),
            (S + 0x208, rng.randrange(0, 16)), (S + 0x20C, (flags << 16) | rng.getrandbits(16)), (S + 0x210, base),
            (S + 0x214, rng.choice([rng.randrange(1, 0x30), 0x10, 0x20])), (S + 0x218, rng.getrandbits(32)), (S + 0x21C, rng.getrandbits(32)),
            (S + 0x228, rng.choice([0x80091D44, 0x80091D44, 0])), (S + 0x22C, rng.choice([0x80091C04, 0])),
            (S + 0x230, rng.choice([0, 0, S + 0x240])), (S + 0x234, rng.choice([3, 10, rng.randrange(0, 12)])),
            (S + 0x238, rng.getrandbits(32)), (S + 0x23C, rng.randrange(0, 16)), (S + 0x258, rng.getrandbits(32)),
            (S + 0x25C, rng.choice([0, S + 0x600, S + 0x600])),
            (S + 0x600, rng.getrandbits(32)), (S + 0x638, rng.choice([0, 1])), (S + 0x63C, rng.getrandbits(32)),
            (0x802594CC, S + 0x600), (0x80259870, rng.choice([0x80091AEC, 0x80091AEC, 0])), (0x80259874, rng.choice([0x80091B68, 0x80091B68, 0]))]
    return out
