"""SE_Skyscraper tests. self = S+0x100 (0x1F00 bytes): event state, lift frames (around 0..0xE, 0xF..0x14, > 0x4B), the 24
swing platform records (active / falling flags, swing step 0..10, heights, base XZ, radius), the lift animation table, and
a vtable whose reset slot is a stubbed routine. Collision object at S+0x2100 (player 1..4, radius, position around the
roof corners: x < 20 with z > 140 or z < 20 with x > 140), movement at S+0x2200. Manager at S+0x10000: players, character
type bytes, flags, geometry table (S+0x30000) whose records point at a model header with a scale at +0x2C."""
import struct


def setup(rng, S):
    f = lambda v: struct.unpack(">I", struct.pack(">f", v))[0]
    self, M = S + 0x100, S + 0x10000
    p = [(0x801A5B44, M), (M + 0x2D874, rng.randrange(1, 5) << 24), (M + 0x2D894, 0x55), (M + 0x2D878, S + 0x3400),
         (M + 0x1E8, S + 0x30000), (M + 0x4F4, 0x777), (M + 0x4F8, S + 0x3800)]
    for o in range(0, 0x18, 4):
        p.append((S + 0x3800 + o, f(rng.uniform(-50, 50))))
    for g in range(6):
        p.append((S + 0x30000 + g * 0x9C, S + 0x2F000 + g * 0x40))
        p.append((S + 0x2F000 + g * 0x40 + 0x2C, f(rng.uniform(0.5, 3))))
        for o in range(4, 0x9C, 4):
            p.append((S + 0x30000 + g * 0x9C + o, rng.getrandbits(32)))
    for k in range(4):
        pb = M + k * 0xB400
        p.append((pb + 0xB8A8, rng.choice([0, 1, 1])))
        p.append((pb + 0xB8A0, rng.choice([0, 1, 2, 3, 4, 5])))           # character id (low byte of the word at +0xB8A3)
        p.append((pb + 0xB900, rng.choice([0, 0x40000, 0x40000, 0])))
    p.append((self, S + 0x2400))
    p += [(S + 0x2418, 0x00100000), (S + 0x241C, 0x80003100)]
    p.append((self + 0xB94, rng.choice([0, 1, 2, 2]) << 8))
    p.append((self + 0xBB8, (rng.choice([0xC7, 3]) << 24) | (rng.choice([0xC7, 4]) << 16)))
    p.append((self + 0xB9C, rng.choice([0, 1])))
    p.append((self + 0x1E80, rng.choice([0, 1])))
    for k in range(2):
        p.append((self + 0x1EA0 + 4 * k, rng.choice([0, 5, 0xE, 0xF, 0x10, 0x11, 0x12, 0x13, 0x14, 0x30, 0x4C, 0x60])))
    n = rng.randrange(4)
    p += [(self + 0x1E8C, n), (self + 0x1E94, S + 0x2500)]
    for k in range(n):
        p += [(S + 0x2500 + 0x20 * k + 4, rng.randrange(8)), (S + 0x2500 + 0x20 * k + 8, rng.randrange(8, 40))]
    for i in range(0x18):
        e = self + i * 0xC8
        p.append((e + 0xC58, rng.choice([0, 1, 1])))
        p.append((e + 0xC5C, rng.choice([0, 0, 1])))
        p.append((e + 0xC60, rng.choice([0, 3, 6, 7, 10]) << 24))
        p.append((e + 0xC68, f(rng.uniform(0, 60))))
        p.append((e + 0xC74, f(rng.uniform(0, 60))))
        p.append((e + 0xC70, f(rng.uniform(-30, 170))))
        p.append((e + 0xC78, f(rng.uniform(-30, 170))))
        p.append((e + 0xC80, f(rng.uniform(0, 3))))
    # update / render fields
    p.append((self + 0xB94, (rng.choice([0, 0x150, 0x160]) << 16) | (rng.choice([0, 1, 2, 2, 4]) << 8)))
    p.append((self + 0xB98, rng.choice([0, 1, 2, 15, 30, 0x168, 0x177, 0x186, 7])))
    p.append((self + 0xB6C, f(rng.choice([0.5, 5.0, 11.0, 12.0, rng.uniform(0, 14)]))))
    p.append((self + 4, rng.randrange(6) << 24))
    p.append((self + 8, f(rng.uniform(0.5, 2))))
    p.append((self + 0xC, f(rng.uniform(-3, 3))))
    for o in (0xB54, 0xB58, 0xB5C):
        p.append((self + o, f(rng.uniform(-50, 150))))
    p.append((self + 0x1EA8, (rng.choice([0, 3, 0x3B]) << 24) | (rng.choice([0, 5]) << 16) | (rng.choice([1, 4, 0x3C]) << 8) | rng.choice([1, 0x3C])))
    for i in range(0x18):
        e = self + i * 0xC8
        p.append((e + 0xBBC, S + 0x2F000 + rng.randrange(6) * 0x40))
        p.append((e + 0xC64, f(rng.uniform(-30, 170))))
        p.append((e + 0xC6C, f(rng.uniform(-30, 170))))
        p.append((e + 0xC7C, rng.randrange(360) << 16))
    corner = rng.choice([0, 1, 2])
    if corner == 0:
        x, z = rng.uniform(-10, 25), rng.uniform(135, 170)
    elif corner == 1:
        x, z = rng.uniform(135, 170), rng.uniform(-10, 25)
    else:
        x, z = rng.uniform(-30, 170), rng.uniform(-30, 170)
    p += [(S + 0x2100, rng.randrange(1, 5) << 24), (S + 0x2104, f(rng.uniform(0, 8))), (S + 0x2108, f(x)),
          (S + 0x210C, f(rng.uniform(0, 70))), (S + 0x2110, f(z))]
    for o in range(3):
        p.append((S + 0x2200 + 4 * o, f(rng.choice([0.0, rng.uniform(-4, 4)]))))
    return p
