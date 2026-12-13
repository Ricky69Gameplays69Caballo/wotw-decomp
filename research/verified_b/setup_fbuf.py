"""libstdc++ basic_filebuf<char> tests: a filebuf at S+0x100 built from a byte map (flags +0xE0 / +0xE2 / +0xE5..+0xEA
0 or 1, open mode +0xDC 0 / 8 / 0x18, buffers 0 or real addresses, mmap window 0 or S+0x700), its get-area record at
S+0x400, a codecvt facet at S+0x500 (vtable S+0x540: encoding / max_length slots with small deltas pointing at stubbed
functions), the default buffer size SDA 0x80259968 = 0x400 / 0x1000 / 0x2000."""


def setup(rng, S):
    b = bytearray(rng.getrandbits(8) for _ in range(0x130))
    def w(off, v):
        b[off:off + 4] = (v & 0xFFFFFFFF).to_bytes(4, "big")
    w(0, S + 0x400)
    w(0xDC, rng.choice([0, 8, 0x18, 0x10]))
    for off in (0xE0, 0xE2, 0xE5, 0xE6, 0xE7, 0xEA):
        b[off] = rng.choice([0, 1])
    b[0xE8] = rng.choice([0, 0, 1]); b[0xE9] = rng.choice([0, 0, 1])
    w(0xEC, rng.choice([0, S + 0x600])); w(0xF4, rng.choice([0, S + 0x680]))
    w(0x10C, rng.choice([0, S + 0x700])); w(0x110, rng.choice([0, 0x100, 0x200000]))
    w(0x114, S + 0x800); w(0x118, S + 0x810); w(0x11C, S + 0x810 + rng.choice([0, 1, 8]))
    w(0x120, S + 0x500)
    out = [(S + 0x100 + k, int.from_bytes(b[k:k + 4], "big")) for k in range(0, 0x130, 4)]
    out += [(S + 0x400 + k, rng.getrandbits(32)) for k in range(0, 0x20, 4)]
    out += [(S + 0x400, S + 0x900), (S + 0x404, rng.choice([0, 1, 4]))]
    out += [(S + 0x50C, S + 0x540), (S + 0x568, (rng.choice([0, 4, -4]) & 0xFFFF) << 16), (S + 0x56C, 0x80091AEC),
            (S + 0x580, (rng.choice([0, 4, -4]) & 0xFFFF) << 16), (S + 0x584, 0x80091B68),
            (0x80259968, rng.choice([0x400, 0x1000, 0x2000]))]
    return out


def args(rng):
    return rng.choice([0, 0x81600A00])

