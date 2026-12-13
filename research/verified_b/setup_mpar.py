"""__match_parallel tests: up to 6 names (string records at S+0x1000, text at S+0x1100 + i*0x10) drawn from a small
alphabet so prefixes are shared; a streambuf S+0x100 whose get record S+0x1800 points at input S+0x1900 (a name or a
prefix of one plus noise) with 0..8 characters available (+4) and a counter (+0x14); its thunk vtable S+0x5A0 has
underflow (+0x40, stub 0x80092930) and uflow (+0x48, stub 0x80092950). Iterators: begin S+0x1810 on the buffer, end
S+0x1818 null with eof set (or not). args(rng): the names' end."""

S0 = 0x81600000
END = [S0 + 0x1000]
WORDS = ["Jan", "Jun", "Jul", "June", "Ju", "J", "Feb", "Mar", "May", "Ma", "abc", "ab", "a", "b"]


def args(rng):
    return END[0]


def setup(rng, S):
    n = rng.choice([0, 1, 2, 3, 4, 6])
    names = rng.sample(WORDS, n)
    out = []
    for i, w in enumerate(names):
        t = S + 0x1100 + i * 0x10
        bs = w.encode() + bytes(16 - len(w))
        out += [(t + k, int.from_bytes(bs[k:k + 4], "big")) for k in range(0, 16, 4)]
        out += [(S + 0x1000 + i * 0x10, t), (S + 0x1004 + i * 0x10, t + len(w)), (S + 0x100C + i * 0x10, t + len(w))]
    END[0] = S + 0x1000 + n * 0x10
    src = rng.choice(names + WORDS) if rng.random() < 0.8 else ""
    src = src[:rng.randint(0, len(src))] if rng.random() < 0.3 else src
    data = (src + rng.choice(["", "x", "e", "y "])).encode() + bytes(16)
    out += [(S + 0x1900 + k, int.from_bytes(data[k:k + 4], "big")) for k in range(0, 16, 4)]
    avail = rng.choice([len(src), len(src) + 1, rng.randint(0, 8), 8])
    out += [(S + 0x100, S + 0x1800), (S + 0x1D0, S + 0x5A0), (S + 0x5E0, 0), (S + 0x5E4, 0x80092930), (S + 0x5E8, 0), (S + 0x5EC, 0x80092950),
            (S + 0x1800, S + 0x1900), (S + 0x1804, avail), (S + 0x1814, rng.getrandbits(32)),
            (S + 0x1810, S + 0x100), (S + 0x1814, rng.getrandbits(8) << 24), (S + 0x1818, rng.choice([0, 0, S + 0x100])),
            (S + 0x181C, (rng.getrandbits(8) << 24) | (rng.choice([1, 1, 0]) << 16) | (rng.choice([1, 1, 0]) << 8))]
    return out
