"""SE_Scrap tests. self = S+0x100 (0xC40 bytes): crane state 0..4 (+0xBC0), crusher state 0..2 / timer near 0x1D, 0x2C,
0xBD (+0xC14/+0xC15), per-player caught / stunned flags, crane progress around the camera thresholds (2, 9, 10, 17, 34),
plate frames, a vtable (+0) whose reset slot points at a stubbed routine. Collision object at S+0x1000 (player 1..4,
radius, position around the crusher box x 0..45, y < 23, z 80..145), offset at S+0x1100. Manager at S+0x10000 with
player records (active flag, state byte 0x17/0x18/other), crane spline / bounds pointers and the entity table."""
import struct


def setup(rng, S):
    f = lambda v: struct.unpack(">I", struct.pack(">f", v))[0]
    self, M = S + 0x100, S + 0x10000
    p = [(0x801A5B44, M), (M + 0x2D874, rng.randrange(1, 5) << 24), (M + 0x2D894, 0x55), (M + 0x2D878, S + 0x3400),
         (M + 0x2D89C, rng.choice([0, 0, 1])), (M + 0x2D87C, S + 0x40000), (M + 0x4F4, 0x1234), (M + 0x4F8, S + 0x3800)]
    p += [(S + 0x3800, f(rng.uniform(5, 50))), (S + 0x3814, f(rng.uniform(5, 50)))]
    for k in range(4):
        pb = M + k * 0xB400
        p.append((pb + 0xB8A8, rng.choice([0, 1, 1])))
        p.append((pb + 0x10000 - 0x73A0 - 3, rng.choice([0x17, 0x18, 0x02, 0x30])))   # state byte (low byte of the word)
    p.append((self + 0, S + 0x900))
    p += [(S + 0x918, 0x00100000), (S + 0x91C, 0x80003100)]
    p.append((self + 0xBB4, rng.choice([0, 0, 0, 1])))
    p.append((self + 0xBC0, rng.choice([0, 1, 2, 3, 4, 5]) << 24))
    p.append((self + 0xC14, (rng.choice([0, 1, 1, 2, 2]) << 24) | (rng.choice([0, 0x1D, 0x2C, 0xBD, 7]) << 16)))
    for k in range(4):
        p.append((self + 0xC18 + 4 * k, rng.choice([0, 1])))
        p.append((self + 0xC28 + 4 * k, rng.choice([0, 1])))
        p.append((self + 0xC04 + 4 * k, rng.choice([0, 1, 0x1D, 9, 0])))
    n = rng.randrange(5)
    p += [(self + 0xBF0, n), (self + 0xBF8, S + 0x800)]
    for k in range(n):
        p += [(S + 0x800 + 0x20 * k + 4, rng.randrange(3)), (S + 0x800 + 0x20 * k + 8, rng.choice([2, 10, 0x1E]))]
    p.append((self + 0xBA8, f(rng.choice([1.0, 3.0, 9.5, 10.5, 17.5, 34.5, rng.uniform(0, 40)]))))
    p.append((self + 0xBB0, f(rng.uniform(0, 40))))
    p.append((self + 0xBAC, rng.choice([0, 1])))
    p.append((self + 0xBB8, rng.choice([0, 1, 5])))
    p.append((self + 0xBBC, rng.choice([0, 0x1000, 0x2000])))
    p.append((self + 0xBE0, rng.choice([0xC7, 3]) << 24))
    p.append((self + 0xBC4, rng.choice([0, 1])))
    p.append((self + 0xBC8, rng.choice([0, 1])))
    for o in range(0x34, 0x58, 4):
        p.append((self + o, f(rng.uniform(-10, 80))))
    p.append((self + 0x38, f(rng.choice([rng.uniform(0, 300), 5.0, 0.0]))))
    p.append((self + 0xBE4, f(rng.uniform(5, 50))))
    p.append((self + 0xBEC, f(rng.uniform(5, 50))))
    p.append((S + 0x1000, rng.randrange(1, 5) << 24))
    p.append((S + 0x1004, f(rng.uniform(0, 6))))
    p += [(S + 0x1008, f(rng.uniform(-10, 60))), (S + 0x100C, f(rng.uniform(0, 30))), (S + 0x1010, f(rng.uniform(70, 155)))]
    for o in range(3):
        p.append((S + 0x1100 + 4 * o, f(rng.uniform(-3, 3))))
    return p
