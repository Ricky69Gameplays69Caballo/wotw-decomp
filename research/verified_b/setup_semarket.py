"""SE_Market tests: self = S+0x100 (0x1000 bytes; state bytes / timers chosen near their transition values), manager at
S+0x10000 with 0..4 players (active flag, XZ position near the switch), sfx object / camera / sound bank pointers, and the
geometry table (MGR+0x1E8) in scratch for the shutter models; the iterator's block data lives at S+0x800."""
import struct


def setup(rng, S):
    f = lambda v: struct.unpack(">I", struct.pack(">f", v))[0]
    self, M = S + 0x100, S + 0x10000
    p = [(0x801A5B44, M), (M + 0x2D874, rng.randrange(5) << 24), (M + 0x2D894, 0x77), (M + 0x2D888, S + 0x3000),
         (M + 0x2D878, S + 0x3400), (M + 0x2D89C, rng.choice([0, 0, 1])), (M + 0x1E8, S + 0x5000)]
    for k in range(4):
        pb = M + k * 0xB400
        p.append((pb + 0xB8A8, rng.choice([0, 1, 1])))
        p.append((pb + 0x10520 - 0x4D04, f(105.0 + rng.uniform(-9, 9))))  # player Z near the switch (102.5, 105), r^2 < 50
        p.append((pb + 0x10520 - 0x4D0C, f(102.5 + rng.uniform(-9, 9))))  # player X
    # +0x180..0x182 shutter geometry ids, +0x183 phase; +0x184 next phase, +0x185 state, +0x186 transition timer
    p.append((self + 0x180, (rng.randrange(4) << 24) | (rng.randrange(4) << 16) | (rng.randrange(4) << 8) | rng.choice([0, 0, 1, 2])))
    p.append((self + 0x184, (rng.choice([0, 1, 2]) << 24) | (rng.choice([0, 0, 1, 2]) << 16) | (rng.choice([1, 2, 0x14, 0]) << 8)))
    p.append((self + 0x18C, (rng.choice([1, 2, 0x100]) << 16) | rng.getrandbits(16)))
    p.append((self + 0x17C, rng.choice([1, 2, 0, 0x8000, 5]) << 16))
    p.append((self + 0x168, rng.choice([0, 1])))
    p.append((self + 0x188, f(rng.uniform(0, 1))))
    # tick machine fields
    p.append((self + 0xF54, rng.choice([0, 1, 2, 3, 4, 5]) << 24))
    p.append((self + 4, rng.choice([0, 0x95, 0x63, 0x31, 0x103, 5, 0x383, 0x31, 0x10])))   # 0x383 = 15 s * 60 - 1
    p.append((self + 8, rng.choice([1, 6, 0x11, 0x20])))
    p.append((self + 0xC, rng.choice([0, 1])))
    p.append((self + 0x10, rng.choice([0, 0, 1])))
    p.append((self + 0x138, rng.randrange(4) << 24))
    p.append((self + 0x160, (rng.choice([0xC7, 3]) << 24) | (rng.choice([0xC7, 5]) << 16)))
    for o in range(0, 0x20, 4):
        p.append((S + 0x800 + o, rng.getrandbits(32)))
    for o in range(0, 0x30, 4):
        p.append((S + 0x3000 + o, f(rng.uniform(0, 2))))
    return p
