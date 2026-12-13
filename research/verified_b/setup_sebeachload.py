"""Beach setup tests (0x80067998 / 0x80067BD4): event at S+0x100 (scroll halfwords +0x3F2C / +0x3F2E / +0x3F30,
model bytes +0x3F20 / +0x3F21); MGR = S+0x10000 with its geometry table (+0x1E8 -> S+0x20000, eight entries of random
words whose header S+0x6000 holds the sizes +0x14 / +0x18 and the scale +0x2C), spawn block +0x4F8 -> S+0x6100 and
the vertex block S+0x6200 the mesh iterator points at."""
import struct


def f32(v):
    return struct.unpack(">I", struct.pack(">f", v))[0]


def setup(rng, S):
    C, M = S + 0x100, S + 0x10000
    p = [(0x801A5B44, M), (M + 0x1E8, S + 0x20000), (M + 0x4F8, S + 0x6100),
         (S + 0x6014, f32(rng.uniform(0.5, 9))), (S + 0x6018, f32(rng.uniform(0.5, 9))), (S + 0x602C, f32(rng.uniform(0.5, 2))),
         (C + 0x3F20, (rng.randrange(8) << 24) | (rng.randrange(8) << 16) | rng.randrange(1 << 16)),
         (C + 0x3F2C, rng.randrange(1 << 32)), (C + 0x3F30, rng.randrange(1 << 32))]
    for k in range(6):
        p.append((S + 0x6100 + 4 * k, f32(rng.uniform(-50, 50))))
    for k in range(16):
        p.append((S + 0x6200 + 4 * k, rng.randrange(1 << 32)))
    for i in range(8):
        p.append((S + 0x20000 + i * 0x9C, S + 0x6000))
        for k in range(1, 39):
            p.append((S + 0x20000 + i * 0x9C + 4 * k, rng.randrange(1 << 32)))
    return p
