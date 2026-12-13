"""Array-destructor tests: the screen object S+0x10000 (0x6500 bytes) is filled with the address of a fake vtable
S+0x8000, so every array element's +0x70 slot finds it; the vtable has a this-adjust halfword at +8 (0, 4 or -8)
and a destructor pointer at +0xC that points at a stub (0x800AE250)."""


def setup(rng, S):
    vt = S + 0x8000
    out = [(S + 0x10000 + off, vt) for off in range(0, 0x6500, 4)]
    adj = rng.choice([0, 4, 0xFFF8])
    out += [(vt + 8, adj << 16), (vt + 0xC, 0x800AE250)]
    return out
