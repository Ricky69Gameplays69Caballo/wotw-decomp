"""Fog / depth sort tests: fog block 0x801F9210 (enable word, colour bytes, start / end), scale 0x80188848 and near
0x80188844; sort list 0x801F9338 -> S+0x100 (count +4, 0..5), view matrix 0x801F932C -> S+0x200, entries
0x801F933C -> S+0x400 whose objects S+0x1000 + k * 0x60 have random positions (sometimes NaN)."""
import struct


def f32(v):
    return struct.unpack(">I", struct.pack(">f", v))[0]


def setup(rng, S):
    p = [(0x801F9210, rng.choice([0, 1, 1])), (0x801F9214, rng.randrange(1 << 32)),
         (0x801F9218, f32(rng.uniform(0, 500))), (0x801F921C, f32(rng.uniform(500, 3000))),
         (0x80188848, f32(rng.uniform(0.5, 2))), (0x80188844, f32(rng.uniform(1, 10))),
         (0x801F9338, S + 0x100), (S + 0x104, rng.randrange(6)), (0x801F932C, S + 0x200), (0x801F933C, S + 0x400)]
    for k in (8, 0x18, 0x28, 0x38):
        p.append((S + 0x200 + k, f32(rng.uniform(-1, 1))))
    for k in range(6):
        o = S + 0x1000 + k * 0x60
        p.append((S + 0x400 + 8 * k, o))
        for j in range(4):
            p.append((o + 0x40 + 4 * j, 0x7FC00000 if rng.random() < 0.05 else f32(rng.uniform(-100, 100))))
    return p
