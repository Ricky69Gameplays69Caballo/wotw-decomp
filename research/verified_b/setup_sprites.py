"""Sprite batch tests: list of n 0x4C-byte sprites at S+0x1000 (texture set pointer, frame index, blend mode, RGBA bytes, UVs,
rect, rotation sin/cos, pivot); texture sets at S+0x3000 with frame tables and texture headers whose extensions are CI
(with or without a split palette copy) or direct. Globals: list pointer/count and the screen offset/scale."""
import struct


def setup(rng, S):
    p = []

    def put(base, blob):
        blob = bytes(blob) + bytes(-len(blob) % 4)
        p.extend((base + i, struct.unpack_from(">I", blob, i)[0]) for i in range(0, len(blob), 4))

    # texture set: +0x10 frame table (8-byte entries, +4 = header index), +0x20 header-pointer table (12-byte entries)
    tset = bytearray(0x30)
    struct.pack_into(">I", tset, 0x10, S + 0x3100)
    struct.pack_into(">I", tset, 0x20, S + 0x3200)
    put(S + 0x3000, tset)
    frames = b"".join(struct.pack(">II", 0, rng.randrange(4)) for _ in range(4))
    put(S + 0x3100, frames)
    hp = bytearray()
    for i in range(4):
        hp += struct.pack(">III", 0 if rng.random() < 0.15 else S + 0x3400 + 0x100 * i, 0, 0)
    put(S + 0x3200, hp)
    for i in range(4):
        h = bytearray(rng.randbytes(0x2C))
        ex = rng.random() < 0.7
        struct.pack_into(">I", h, 0x28, S + 0x3800 + 0x100 * i if ex else 0)
        put(S + 0x3400 + 0x100 * i, h)
        e = bytearray(rng.randbytes(0x2C))
        e[1] = rng.choice([8, 9, 0xE, 4])
        struct.pack_into(">I", e, 0x1C, rng.choice([0, S + 0x3C00]))
        put(S + 0x3800 + 0x100 * i, e)
    n = rng.randrange(0, 5)
    lst = bytearray()
    for i in range(n):
        s = bytearray(rng.randbytes(0x4C))
        struct.pack_into(">III", s, 0, rng.choice([0, S + 0x3000, S + 0x3000, S + 0x3040]), rng.randrange(4), rng.choice([0, 1, 2, 2]))
        unit = rng.random() < 0.3
        vals = [rng.uniform(0, 1) for _ in range(4)]
        if unit: vals = [0.0, 0.0, 1.0, 1.0]                     # rect (one - x) gives the "no flip" corner case
        struct.pack_into(">4f", s, 0x1C, *[rng.uniform(0, 1) for _ in range(4)])
        struct.pack_into(">4f", s, 0x2C, vals[0], vals[1], vals[2], vals[3])
        rot = rng.random() < 0.5
        struct.pack_into(">2f", s, 0x3C, *(rng.uniform(-1, 1) for _ in range(2)) if rot else (0.0, 0.0))
        struct.pack_into(">2f", s, 0x44, rng.uniform(0, 1), rng.uniform(0, 1))
        lst += s
    put(S + 0x1000, lst)
    put(S + 0x3040, bytes(0x30))
    p += [(0x801886B8, S + 0x1000), (0x801886BC, n)]
    put(0x801886C8, struct.pack(">4f", rng.uniform(-10, 10), rng.uniform(-10, 10), rng.uniform(100, 640), rng.uniform(100, 480)))
    return p
