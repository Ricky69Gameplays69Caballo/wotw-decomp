"""Banquet update tests (0x800664BC): event at S+0x100 (cloth running +0x30AC, frame +0x3098 near the stage ends,
length +0x3096, stage +0x309C 0..3, effects +0x30CC / +0x30CD, countdown +0x30D0 0..2, hazard kind +0x30D4 0..4 and
tick +0x30D8 at the path edges, cloth origin +0x30A0, path points); MGR = S+0x8000 (reset flag +0x2D89C)."""
import struct

NONE = 0xC7
EDGES = [0, 3, 4, 7, 8, 0x17, 0x18, 0x43, 0x44, 0x48, 0x4B, 0x4C, 0x52, 0x63, 0x64, 0x6B, 0x6C, 0x82, 0x8C, 0x96,
         0x9F, 0xA0, 0x27, 0x28, 0x50, 0x10]


def f32(v):
    return struct.unpack(">I", struct.pack(">f", v))[0]


def setup(rng, S):
    C, M = S + 0x100, S + 0x8000
    length = rng.randrange(5, 60)
    p = [(0x801A5B44, M), (M + 0x2D89C, rng.choice([0, 0, 1])),
         (C + 0x30AC, rng.choice([0, 1, 1])), (C + 0x3094, length & 0xFFFF),
         (C + 0x3098, f32(rng.choice([0.0, 1.0, length - 1.5, length - 1.0, rng.uniform(0, length), 30.0, 70.0]))),
         (C + 0x309C, (rng.randrange(4) << 24) | (rng.choice([0, 1, 2, 3]) << 16)),
         (C + 0x30CC, (rng.choice([NONE, 2]) << 24) | (rng.choice([NONE, 4]) << 16)),
         (C + 0x30D0, rng.choice([0, 1, 1, 2])),
         (C + 0x30D4, rng.choice([0, 1, 2, 3, 3, 4]) << 24), (C + 0x30D8, rng.choice(EDGES + [rng.randrange(0xA2)]))]
    for j in range(12):
        p.append((C + 0x30A0 + 4 * j, f32(rng.uniform(-50, 50))))
    for j in range(3):
        p.append((C + 0x3420 + 4 * j, f32(rng.uniform(-50, 50))))
    return p
