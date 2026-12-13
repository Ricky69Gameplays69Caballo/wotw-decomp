"""pad-and-write tests: a streambuf S+0x100 whose put record (+4) S+0x1840 points at S+0x1A00 with 0..10 bytes of
room; overflow (thunk vtable S+0x5A0, slot +0x68) on a stub; an ostreambuf_iterator S+0x1820 (ok 0 / 1); text at
S+0x1100 starting with a sign, a "0x" prefix or a digit."""


def setup(rng, S):
    t = rng.choice([b"+12", b"-7", b"0x1f", b"12345", b"0", b"x", b"+"]) + bytes(12)
    out = [(S + 0x1100 + k, int.from_bytes(t[k:k + 4], "big")) for k in range(0, 12, 4)]
    out += [(S + 0x104, S + 0x1840), (S + 0x1D0, S + 0x5A0), (S + 0x608, 0), (S + 0x60C, 0x80092950),
            (S + 0x1840, S + 0x1A00), (S + 0x1848, rng.choice([0, 3, 10, 40])), (S + 0x1854, rng.getrandbits(32)),
            (S + 0x1820, S + 0x100), (S + 0x1824, rng.choice([1, 1, 1, 0]))]
    return out


def args(rng):
    return 0x81601100 + rng.randint(0, 5)
