"""num_put integer insertion tests: ios S+0xA00 (width +0x18, numpunct +0x40 -> S+0x280 whose vtable +0xC -> S+0x2C0
has thousands_sep in slot +0x18 on a stub, grouping string +0x44 / +0x48 empty or one / two bytes at S+0x1040);
digits at S+0x1100 (args(rng): their end, 0..12 characters); an iterator S+0x1810; a find range at S+0x1200 with a
probe character S+0x1300."""

S0 = 0x81600000
END = [S0 + 0x1100]


def args(rng):
    return END[0]


def setup(rng, S):
    n = rng.randint(0, 12)
    END[0] = S + 0x1100 + n
    d = bytes(rng.choice(b"0123456789abcx-+") for _ in range(16))
    out = [(S + 0x1100 + k, int.from_bytes(d[k:k + 4], "big")) for k in range(0, 16, 4)]
    g = rng.choice([0, 0, 1, 2])
    out += [(S + 0xA18, rng.choice([0, 3, 20])), (S + 0xA40, S + 0x280), (S + 0xA44, S + 0x1040), (S + 0xA48, S + 0x1040 + g),
            (S + 0x1040, 0x03020000), (S + 0x28C, S + 0x2C0), (S + 0x2D8, rng.choice([0, 4]) << 16), (S + 0x2DC, 0x80091AEC),
            (S + 0x1810, rng.getrandbits(32)), (S + 0x1814, rng.getrandbits(32))]
    t = bytes(rng.choice(b"abcde\x80\xff") for _ in range(16))
    out += [(S + 0x1200 + k, int.from_bytes(t[k:k + 4], "big")) for k in range(0, 16, 4)]
    out += [(S + 0x1300, rng.choice(b"abcxe\x80\xff") << 24)]
    return out
