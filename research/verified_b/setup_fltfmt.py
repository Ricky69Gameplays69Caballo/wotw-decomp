"""Float formatting tests: an ecvt-style digit string at S+0xA00 (ASCII digits, some trailing zeros, NUL), an output
buffer at S+0xD00, the nan / inf name tables at SDA 0x80259978 / 0x80259980 pointing at strings S+0xB00..; args(): a
flags word mixing fixed / scientific (0x40 / 0x80), showpoint 0x400, showpos 0x800, uppercase 0x4000."""


def setup(rng, S):
    d = bytes(rng.choice(b"0123456789") for _ in range(rng.choice([1, 3, 8, 17, 40]))) + b"0" * rng.choice([0, 2]) + b"\0"
    d = d + bytes(0x40 - len(d) % 0x40)
    out = [(S + 0xA00 + k, int.from_bytes(d[k:k + 4], "big")) for k in range(0, len(d), 4)]
    names = b"nan\0NAN\0inf\0INF\0"
    out += [(S + 0xB00 + k, int.from_bytes(names[k:k + 4], "big")) for k in range(0, 16, 4)]
    out += [(0x80259978, S + 0xB00), (0x8025997C, S + 0xB04), (0x80259980, S + 0xB08), (0x80259984, S + 0xB0C)]
    out += [(S + 0xD00 + k, 0) for k in range(0, 0x100, 4)]
    out += [(S + 0x704, S + 0x710), (S + 0x714, rng.getrandbits(32))]
    return out


def args(rng):
    return rng.choice([0, 0x40, 0x80, 0xC0]) | rng.choice([0, 0x400]) | rng.choice([0, 0x800]) | rng.choice([0, 0x4000])
