"""Sound-cue step tests: cue at S+0x100 (child cue at S+0x800, spawned cue at S+0x900 returned by the stub), definition at
S+0x400 (step table S+0x500: nested flag, sample, volume / delay / pitch ranges; bank S+0x600; order mode; step count; last
random pick), voice group S+0x700 (loop flag, voice slots, voice count). Frame ticks = 3 so new delays usually defer."""
import struct


def setup(rng, S):
    p = []

    def put(base, blob):
        blob = bytes(blob) + bytes(-len(blob) % 4)
        p.extend((base + i, struct.unpack_from(">I", blob, i)[0]) for i in range(0, len(blob), 4))

    def f(x): return struct.pack(">f", x)

    nsteps = rng.randrange(1, 4)
    steps = bytearray()
    for i in range(nsteps):
        s = bytearray(0x24)
        struct.pack_into(">II", s, 0, 1 if rng.random() < 0.15 else 0, rng.randrange(0x100))
        one = rng.random() < 0.4
        struct.pack_into(">ff", s, 0xC, *((1.0, 1.0) if one else (rng.uniform(0.5, 1), rng.uniform(1, 1.5))))
        struct.pack_into(">II", s, 0x14, rng.randrange(0, 8), rng.randrange(4, 20))
        struct.pack_into(">ff", s, 0x1C, *((1.0, 1.0) if rng.random() < 0.4 else (rng.uniform(0.5, 1), rng.uniform(1, 2))))
        steps += s
    put(S + 0x500, steps)
    put(S + 0x600, bytes(0x18) + struct.pack(">I", rng.randrange(8)))
    d = bytearray(0xA0)
    struct.pack_into(">II", d, 0x7C, S + 0x500, S + 0x600)
    struct.pack_into(">I", d, 0x8C, rng.choice([0, 1, 2, 3, 4, 4, 2]))
    d[0x97] = nsteps if rng.random() < 0.95 else 0
    d[0x9B] = rng.randrange(nsteps)
    put(S + 0x400, d)
    g = bytearray(0x80)
    struct.pack_into(">I", g, 0x1C, rng.choice([0, 0xFFFFFFFF, 2]))
    for k in range(4): struct.pack_into(">I", g, 0x2C + 4 * k, rng.choice([0, 0, 1, 2]))
    struct.pack_into(">I", g, 0x6C, rng.randrange(0, 3))
    put(S + 0x700, g)

    def cue(base, child, delay):
        c = bytearray(rng.randbytes(0x190))
        struct.pack_into(">II", c, 4, rng.choice([0, 1]), S + 0x400)
        struct.pack_into(">I", c, 0x18, S + 0x700)
        struct.pack_into(">I", c, 0x1C, rng.randrange(0, 4))
        struct.pack_into(">I", c, 0x24, S + 0x500 + 0x24 * rng.randrange(nsteps))
        c[0x28] = rng.randrange(nsteps)
        struct.pack_into(">I", c, 0x6C, rng.randrange(0, 2))
        struct.pack_into(">I", c, 0x70, child)
        for k, off in enumerate((0x7C, 0x8C, 0xD8, 0x11C, 0x160, 0x170)): c[off:off + 4] = f(rng.uniform(0.2, 2))
        c[0x164:0x168] = f(rng.choice([0.0, 0.5]))
        struct.pack_into(">i", c, 0x94, delay)
        for k in range(4): struct.pack_into(">i", c, 0x98 + 4 * k, rng.choice([-1, 0, 2, 3, 7]))
        put(base, c)

    cue(S + 0x100, rng.choice([0, 0, S + 0x800]), rng.choice([-1, 0, 2, 3, 9]))
    cue(S + 0x800, 0, rng.choice([-1, 9, 2]))
    cue(S + 0x900, 0, -1)
    p += [(0x80259D70, 3), (0x800F8988, struct.unpack(">I", f(0.0))[0]), (0x800F898C, struct.unpack(">I", f(1.0))[0])]
    return p
