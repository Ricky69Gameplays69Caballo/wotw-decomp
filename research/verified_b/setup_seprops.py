"""Prop render tests (0x8006D9F8): event at S+0x100 with its geometry table (+0xC -> S+0x20000, eight entries whose
header S+0x3000 holds the scale at +0x2C), seven props with geometry 0..7, light geometry bytes, run flag +0xE4,
light state 0..2 and counter around the blink limits."""
import struct


def f32(v):
    return struct.unpack(">I", struct.pack(">f", v))[0]


def setup(rng, S):
    C = S + 0x100
    p = [(C + 0xC, S + 0x20000), (S + 0x302C, f32(rng.uniform(0.5, 2))), (C + 0xE4, rng.choice([0, 0, 1])),
         (C + 0xD0, int.from_bytes(bytes(rng.randrange(8) for _ in range(4)), "big")),
         (C + 0xD4, (rng.randrange(8) << 24) | (rng.choice([0, 1, 2]) << 16) | (rng.choice([0, 9, 10, 11, 14, 15, 20, 21, 22, 23, 38, 39, 40, 41]) << 8))]
    for i in range(8):
        p.append((S + 0x20000 + i * 0x9C, S + 0x3000))
    for k in range(7):
        e = C + k * 0x10
        p += [(e + 0x34, f32(rng.uniform(-50, 50))), (e + 0x38, f32(rng.uniform(-50, 50))),
              (e + 0x3C, f32(rng.uniform(-50, 50))), (e + 0x40, rng.randrange(8) << 16)]
    return p
