"""SE_Scrap render tests: self = S+0x100 with crane angle (+0x64), path position (+0x34), four geometry ids (+0x68..0x6B,
0..3) and the arena geometry table (+0xC -> S+0x2000, records of 0x9C whose first word points at a model header with a
scale at +0x2C); manager at S+0x10000 with the entity block pointer used for the lighting set."""
import struct


def setup(rng, S):
    f = lambda v: struct.unpack(">I", struct.pack(">f", v))[0]
    self, M = S + 0x100, S + 0x10000
    p = [(0x801A5B44, M), (M + 0x2D87C, S + 0x30000)]
    p.append((self + 0x64, f(rng.uniform(-400, 400))))
    for o in (0x34, 0x38, 0x3C):
        p.append((self + o, f(rng.uniform(-100, 100))))
    ids = [rng.randrange(4) for _ in range(4)]
    p.append((self + 0x68, (ids[0] << 24) | (ids[1] << 16) | (ids[2] << 8) | ids[3]))
    p.append((self + 0xC, S + 0x2000))
    for g in range(4):
        p.append((S + 0x2000 + g * 0x9C, S + 0x1800 + g * 0x40))
        p.append((S + 0x1800 + g * 0x40 + 0x2C, f(rng.uniform(0.2, 3))))
    return p
