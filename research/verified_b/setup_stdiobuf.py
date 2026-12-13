"""stdio_filebuf / codecvt / collate tests: a streambuf at S+0x100 with get record S+0x400 and put record S+0x480
(cur / base around S+0x900), a newlib FILE at S+0x300 (_p -> S+0xA00, _r and _w -1..3, _flags 0 / 0x20, _file small,
_lbfsize 0 / -8), an fpos at S+0x500, character data at S+0xA00 / S+0xB00 (some '\\n'), EH context S+0x700."""


def setup(rng, S):
    s = S + 0x100
    out = [(s + k, rng.getrandbits(32)) for k in range(0, 0xD8, 4)]
    out += [(s, S + 0x400), (s + 4, S + 0x480), (s + 0xD4, S + 0x300)]
    cur = S + 0x900 + rng.choice([0, 1, 4])
    out += [(S + 0x400, cur), (S + 0x404, rng.getrandbits(32)), (S + 0x410, cur - rng.choice([0, 1])),
            (S + 0x414, rng.getrandbits(32)),
            (S + 0x480, cur), (S + 0x490, cur - rng.choice([0, 0, 2]))]
    out += [(S + 0x300, S + 0xA00 + rng.choice([0, 1])), (S + 0x304, rng.choice([0xFFFFFFFF, 0, 1, 3])),
            (S + 0x308, rng.choice([0xFFFFFFFF, 0, 1, 3])),
            (S + 0x30C, (rng.choice([0, 0x20, 0x8]) << 16) | rng.randrange(8)),
            (S + 0x318, rng.choice([0, 0xFFFFFFF8]))]
    out += [(S + 0x500, rng.getrandbits(32)), (S + 0x504, rng.getrandbits(32))]
    for k in range(0, 0x40, 4):
        b = bytes(rng.choice([0x0A, 0x41, 0x80, rng.getrandbits(8)]) for _ in range(4))
        out += [(S + 0xA00 + k, int.from_bytes(b, "big")), (S + 0xB00 + k, int.from_bytes(b, "big") ^ rng.choice([0, 1 << 8]))]
    out += [(S + 0x704, S + 0x710), (S + 0x714, rng.getrandbits(32))]
    return out


def args(rng):
    return rng.choice([0xFFFFFFFF, 0x0A, 0x41, rng.getrandbits(8)])
