"""Cabin suit cloth tests (0x8006C5A8), cross-fade branch (current animation != target); same state as
setup_secabincloth.py, whose generator this file repeats with the target forced away from the current animation."""
import struct


def f32(v):
    return struct.unpack(">I", struct.pack(">f", v))[0]


def setup(rng, S):
    M, O = S + 0x8000, S + 0x3000
    p = [(0x801A5B44, M), (M + 0x2D880, O), (M + 0x2D878, S + 0x6000), (O + 0xE4, rng.choice([0, 0, 0, 1]))]
    for j in range(3):
        p.append((S + 0x6000 + 0x2AC + 0x10 * j, f32(rng.uniform(-1, 1))))
    for i in range(2):
        r = O + 0xEC + i * 0xB68
        st = 0x801A5E18 + i * 0x2C54
        cur = rng.randrange(3)
        to = rng.choice([x for x in range(3) if x != cur])
        p += [(r + 0xB5C, rng.choice([0, 1, 1, 2]) << 24), (r + 0xB60, f32(rng.uniform(0.5, 2))),
              (st + 0x2C4C, (cur << 8) | to), (st + 0x2C50, (rng.choice([0, 1]) << 24) | (rng.randrange(1, 4) << 16)),
              (st + 0x2C44, rng.randrange(1 << 32)), (st + 0x2C48, rng.randrange(1 << 32)),
              (st + 0xB98, f32(rng.uniform(0, 1))), (st + 0xB9C, rng.randrange(1 << 32)), (st + 0xBA0, rng.randrange(1 << 32))]
        for j in range(3):
            p += [(r + 0xB3C + 4 * j, f32(rng.uniform(-50, 50))), (st + 0x2C34 + 4 * j, rng.randrange(1 << 32))]
    return p
