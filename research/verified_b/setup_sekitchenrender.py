"""Kitchen render tests (0x8006F68C): event at S+0x100 with state +8 in 0..5, step +9 in 0..52, model bytes
+0x10..+0x12, +0x16..+0x18 and three counter geometry pointers +0x1C..+0x24; MGR = S+0x8000 with its geometry table
(+0x1E8 -> S+0x20000, eight entries whose header S+0x4000 holds the scale +0x2C)."""
import struct


def f32(v):
    return struct.unpack(">I", struct.pack(">f", v))[0]


def setup(rng, S):
    C, M = S + 0x100, S + 0x8000
    b = lambda: rng.randrange(8)
    p = [(0x801A5B44, M), (M + 0x1E8, S + 0x20000), (S + 0x402C, f32(rng.uniform(0.5, 2))),
         (C + 8, (rng.randrange(6) << 24) | (rng.choice([0, 1, 26, 51, 52, rng.randrange(53)]) << 16)),
         (C + 0x10, (b() << 24) | (b() << 16) | (b() << 8)), (C + 0x14, (b() << 8) | b()), (C + 0x18, b() << 24)]
    for k in range(3):
        p.append((C + 0x1C + 4 * k, S + 0x20000 + b() * 0x9C))
    for i in range(8):
        p.append((S + 0x20000 + i * 0x9C, S + 0x4000))
    return p
