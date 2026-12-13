"""ios_base::Init / filebuf-for-FILE tests: reference count 0x80259938 around 0 / 1; a FILE at S+0x200; the new filebuf
S+0x400 whose buffer part's open byte (+0xD4+0xC) is 0 or 1 and whose thunk vtable (+0xD0) S+0x600 has a deleting
destructor stub (0x80091AEC) with delta 0 / 4 in slot +8; EH context S+0x700 with a valid chain."""


def setup(rng, S):
    out = [(0x80259938, rng.choice([0, 1, 2, 0xFFFFFFFF, 5])), (S + 0x20C, rng.getrandbits(32))]
    out += [(S + 0x4E0, (rng.choice([0, 1]) << 24) | rng.getrandbits(24)), (S + 0x4D0, S + 0x600),
            (S + 0x608, (rng.choice([0, 4, 0xFFFC]) << 16) | rng.getrandbits(16)), (S + 0x60C, 0x80091AEC)]
    out += [(S + 0x704, S + 0x710), (S + 0x714, rng.getrandbits(32))]
    return out
