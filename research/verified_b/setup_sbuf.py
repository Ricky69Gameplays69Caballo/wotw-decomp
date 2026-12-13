"""basic_streambuf tests: a streambuf at S+0x100 whose get / put record pointers are its own records (+8 / +0x68) or
external ones (S+0x400 / S+0x480); every record points into a data buffer at S+0xA00 with an available count of
-1 / 0 / 3 / 0x10; vtable (+0xD0) at S+0x5A0 with underflow / uflow / overflow / imbue slots on stubs; the caller's
buffer at S+0xC00; EH context S+0x700 with a valid chain record."""


def rec(rng, a, avail_off, S):
    out = [(a + k, rng.getrandbits(32)) for k in range(0, 0x18, 4)]
    out += [(a, S + 0xA00 + rng.choice([0, 2])), (a + avail_off, rng.choice([0xFFFFFFFF, 0, 3, 0x10]))]
    return out


def setup(rng, S):
    s = S + 0x100
    out = [(s + k, rng.getrandbits(32)) for k in range(0, 0xD8, 4)]
    out += [(s, rng.choice([s + 8, S + 0x400])), (s + 4, rng.choice([s + 0x68, S + 0x480])), (s + 0xD0, S + 0x5A0)]
    out += rec(rng, s + 8, 4, S) + rec(rng, S + 0x400, 4, S) + rec(rng, s + 0x68, 8, S) + rec(rng, S + 0x480, 8, S)
    for slot, fn in ((0x40, 0x80091AEC), (0x48, 0x80091B68), (0x68, 0x80091C04), (0x70, 0x80091D44)):
        out += [(S + 0x5A0 + slot, (rng.choice([0, 4]) & 0xFFFF) << 16), (S + 0x5A4 + slot, fn)]
    out += [(S + 0xA00 + k, rng.getrandbits(32)) for k in range(0, 0x40, 4)]
    out += [(S + 0xC00 + k, rng.getrandbits(32)) for k in range(0, 0x40, 4)]
    out += [(S + 0x704, S + 0x710), (S + 0x714, rng.getrandbits(32))]
    return out


def args(rng):
    return rng.choice([0, 0x81600400])
