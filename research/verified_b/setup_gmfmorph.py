"""MFGC morph-section tests: the PPC read callback at S+0x20 streams from S+0x10000; model at S+0x100 with objects at S+0x2000
(+0x20 -> texture records at S+0x3000 + 0x100*obj)."""
import struct


def _code(S):
    cur = S + 0x10
    hi, lo = (cur + 0x8000) >> 16, cur & 0xFFFF
    return [0x3CC00000 | hi, 0x80A60000 | lo, 0x2C040000, 0x4182001C, 0x88E50000, 0x98E30000,
            0x38630001, 0x38A50001, 0x3884FFFF, 0x4BFFFFE4, 0x90A60000 | lo, 0x4E800020]


def setup(rng, S):
    out = bytearray(struct.pack(">I", 0x4D464743 if rng.random() < 0.9 else 0x4D464744))
    n = rng.randrange(0, 4)
    out += struct.pack(">I", n)
    for i in range(n):
        m = rng.randrange(0, 4)
        out += struct.pack(">HHH", rng.randrange(3), rng.randrange(4), m)
        for k in range(m):
            c = rng.randrange(0, 4)
            out += struct.pack(">H", c) + rng.randbytes(c * 8)
    out += bytes(-len(out) % 4)
    p = [(S + 0x10, S + 0x10000)] + [(S + 0x20 + 4 * i, w) for i, w in enumerate(_code(S))]
    p += [(S + 0x10000 + i, struct.unpack_from(">I", out, i)[0]) for i in range(0, len(out), 4)]
    p.append((S + 0x100 + 0x14, S + 0x2000))
    for o in range(3): p.append((S + 0x2000 + 0x34 * o + 0x20, S + 0x3000 + 0x100 * o))
    return p
