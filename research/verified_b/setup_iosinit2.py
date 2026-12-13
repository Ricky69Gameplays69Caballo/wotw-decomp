"""standard stream construction tests: locale count 0x80259964 and stdio sync flag 0x8025993C around 0 / 1;
_impure_ptr -> S+0x600 with random stdin / stdout / stderr; the ostream objects returned by the constructor stub
(S+0x300 / 0x310 / 0x320) point at ios areas S+0x380 / 0x3A0 / 0x3C0; EH context S+0x700 with a valid chain."""


def setup(rng, S):
    out = [(0x80259964, rng.choice([0, 1, 0xFFFFFFFF])), (0x8025993C, rng.choice([0, 1, 0x100])), (0x802594CC, S + 0x600)]
    out += [(S + 0x604 + k, rng.getrandbits(32)) for k in (0, 4, 8)]
    out += [(S + 0x300, S + 0x380), (S + 0x310, S + 0x3A0), (S + 0x320, S + 0x3C0)]
    out += [(S + 0x380 + k, rng.getrandbits(32)) for k in range(0, 0x60, 4)]
    out += [(S + 0x704, S + 0x710), (S + 0x714, rng.getrandbits(32))]
    return out
