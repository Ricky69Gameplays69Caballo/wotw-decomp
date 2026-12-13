"""Arena grid tests (0x80012434 / 0x800124F8 / 0x800125EC): control at S+0x100 whose icon colour pointers point at
colour blocks in S+0x3000 (alpha 0, mid, 0x7F, 0x80 or large), highlighted arena 0..11, fade step +-1..8, wobble
state around its thresholds; unlock flags at 0x801A5B8C; MGR = S+0x8000 with the front end at S+0x20000."""
import struct


def f32(v):
    return struct.unpack(">I", struct.pack(">f", v))[0]


def setup(rng, S):
    C, M = S + 0x100, S + 0x8000
    p = [(0x801A5B44, M), (M + 0x518, S + 0x20000), (C + 0x44, rng.choice([0, 1, 1, 1])),
         (C + 0x4C, rng.choice([0, 1])), (C + 0x3C, f32(rng.uniform(0, 600))), (C + 0x40, f32(rng.uniform(0, 400))),
         (C + 0x8D8, f32(rng.uniform(-2, 8))), (C + 0x8DC, f32(rng.choice([0.0, 1.0, 50.0, 359.0, 361.0, 800.0]))),
         (C + 0x8E0, f32(rng.choice([0.0, 0.01, 0.05, 0.1, 0.2, -0.1]))),
         (C + 0x8E4, f32(rng.uniform(-1, 2))), (C + 0x8E8, f32(rng.uniform(0, 2))),
         (C + 0x8EC, (rng.randrange(12) << 8) | (rng.choice([1, 4, 8, 0xFF, 0xF8]) << 0) & 0xFFFF)]
    p[-1] = (C + 0x8EC, (rng.randrange(256) << 24) | (rng.randrange(12) << 16) | (rng.choice([1, 4, 8, 0xFF, 0xF8]) << 8))
    for i in range(11):
        col = S + 0x3000 + i * 0x10
        p += [(C + 0x9C + i * 0x2C, col), (col + 0xC, rng.choice([0, 0, 1, 0x40, 0x7F, 0x80, 0x90, 0xFFFFFFF0]))]
        p.append((0x801A5B8C + i * 4, rng.choice([0, 1])))
    return p
