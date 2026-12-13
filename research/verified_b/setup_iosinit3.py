"""standard stream teardown tests: the four stream objects' ios pointers (0x80245D98 / E08 / E70 / ED8) -> S+0x200 /
0x280 / 0x300 / 0x380, each with a buffer word (+0x5C) null or not, and a destructor vtable (+0x54) S+0x500 (stub
0x80091AEC, delta 0 / 4); detached buffers from the rdbuf stub (S+0x400 or null) have a thunk vtable (+0xD0) S+0x540
(stub 0x80091B68); locale count 0x80259964 around 1; EH context S+0x700 with a valid chain. Also a string-holding
object at S+0x600 with storage pointer / end of storage."""


def setup(rng, S):
    out = [(0x80259964, rng.choice([0, 1, 2]))]
    for g, i in zip((0x80245D98, 0x80245E08, 0x80245E70, 0x80245ED8), (0x200, 0x280, 0x300, 0x380)):
        out += [(g, S + i), (S + i + 4, rng.getrandbits(32)), (S + i + 0x5C, rng.choice([0, S + 0x400])), (S + i + 0x54, S + 0x500)]
    out += [(S + 0x508, (rng.choice([0, 4]) << 16)), (S + 0x50C, 0x80091AEC), (S + 0x4D0, S + 0x540),
            (S + 0x548, (rng.choice([0, 0xFFF8]) << 16)), (S + 0x54C, 0x80091B68)]
    p = rng.choice([0, S + 0x800])
    out += [(S + 0x608, p), (S + 0x614, p + rng.choice([0x10, 0x80, 0x81, 0x200]))]
    out += [(S + 0x704, S + 0x710), (S + 0x714, rng.getrandbits(32))]
    return out
