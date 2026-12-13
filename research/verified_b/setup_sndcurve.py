"""Cue curve tests: cue at S+0x100 (definition S+0x400, clock, voices, pitch scale), definition with up to 4 curves (12-byte
entries: point list S+0x800 + 0x100*i, target 0..4, point count) whose points (u32 time, float value) are increasing."""
import struct


def setup(rng, S):
    p = []

    def put(base, blob):
        blob = bytes(blob) + bytes(-len(blob) % 4)
        p.extend((base + i, struct.unpack_from(">I", blob, i)[0]) for i in range(0, len(blob), 4))

    nc = rng.randrange(0, 5)
    d = bytearray(0xA0)
    for i in range(nc):
        n = rng.randrange(0, 5)
        struct.pack_into(">IIH", d, 12 * i, S + 0x800 + 0x100 * i, rng.randrange(5), n)
        t = 0
        pts = bytearray()
        for k in range(max(n, 1) + 1):
            pts += struct.pack(">If", t, rng.uniform(-1, 2))
            t += rng.randrange(1, 40)
        if rng.random() < 0.1: struct.pack_into(">I", pts, 8 * (n - 1) if n else 0, 0)   # zero-length curve
        put(S + 0x800 + 0x100 * i, pts)
    d[0x98] = nc
    put(S + 0x400, d)
    c = bytearray(rng.randbytes(0x180))
    struct.pack_into(">I", c, 8, S + 0x400)
    struct.pack_into(">I", c, 0x20, rng.randrange(0, 500))
    struct.pack_into(">I", c, 0x6C, rng.randrange(0, 4))
    struct.pack_into(">f", c, 0x11C, rng.uniform(0.5, 2))
    put(S + 0x100, c)
    p.append((0x80259D70, rng.randrange(1, 5)))
    return p
