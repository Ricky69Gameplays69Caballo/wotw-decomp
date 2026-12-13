"""COL_DoesSphereIntersectPlane: sphere S+0x100 (+4 radius 0..4, +8 centre in -3..3), triangle plane S+0x200 (a, b, c
near unit, d in -4..4); the stubbed closest-point call writes one of a few fixed points, so both the near-plane and
inside-radius branches are reached."""
import struct


def f(x):
    return struct.unpack(">I", struct.pack(">f", x))[0]


def setup(rng, S):
    out = [(S + 0x104, f(rng.uniform(0, 4))), (S + 0x204, f(rng.uniform(-1, 1))),
           (S + 0x208, f(rng.uniform(-1, 1))), (S + 0x20C, f(rng.uniform(-4, 4)))]
    out.append((S + 0x200, f(rng.choice([0.0, 1.0, -1.0, rng.uniform(-1, 1)]))))
    for i in range(3):
        out.append((S + 0x108 + 4 * i, f(rng.choice([0.0, 1.0, -2.0, rng.uniform(-3, 3)]))))
    return out
