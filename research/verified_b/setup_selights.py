"""Event helper tests (0x80072448 / 0x800724C8): event at S+0x100 with three model bytes +0x180..+0x182, gate bytes
+0x183 / +0x185, stretch +0x188, object position +0x20 and state +0xF54 in 0..3; MGR = S+0x8000 with its geometry
table (+0x1E8 -> S+0x20000, eight entries with the header S+0x4000 holding the scale +0x2C). The output list is
S+0x6000 (r4)."""
import struct


def f32(v):
    return struct.unpack(">I", struct.pack(">f", v))[0]


def setup(rng, S):
    C, M = S + 0x100, S + 0x8000
    p = [(0x801A5B44, M), (M + 0x1E8, S + 0x20000), (S + 0x402C, f32(rng.uniform(0.5, 2))),
         (C + 0x180, (rng.randrange(8) << 24) | (rng.randrange(8) << 16) | (rng.randrange(8) << 8) | rng.choice([0, 0, 1])),
         (C + 0x184, rng.choice([0, 0, 1]) << 16), (C + 0x188, f32(rng.uniform(0.1, 3))),
         (C + 0xF54, rng.randrange(4) << 24)]
    for j in range(3):
        p.append((C + 0x20 + 4 * j, f32(rng.uniform(-50, 50))))
    for i in range(8):
        p.append((S + 0x20000 + i * 0x9C, S + 0x4000))
    return p
