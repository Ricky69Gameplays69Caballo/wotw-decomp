"""Cabin reset tests (0x8006A2F0): event at S+0x100 (loaded flag +0x2F4, animation list count +0xB78 = 0..3 with
records at S+0x3100), MGR = S+0x8000 (geometry table S+0x20000, event box W(+0x4F8) -> S+0x3000, 0..4 players with
character class 0..9 at +0xB8A3)."""
import struct


def f32(v):
    return struct.unpack(">I", struct.pack(">f", v))[0]


def setup(rng, S):
    C, M = S + 0x100, S + 0x8000
    p = [(0x801A5B44, M), (M + 0x1E8, S + 0x20000), (M + 0x4F8, S + 0x3000), (M + 0x2D874, rng.randrange(5) << 24),
         (C + 0x2F4, rng.choice([0, 1, 1])), (C + 0xB78, rng.randrange(4)), (C + 0xB80, S + 0x3100)]
    for o in range(0, 0x18, 4):
        p.append((S + 0x3000 + o, f32(rng.uniform(-100, 100))))
    for k in range(4):
        a = M + k * 0xB400 + 0xB8A3
        p.append((a & ~3, rng.randrange(10) << (8 * (3 - (a & 3)))))
    return p
