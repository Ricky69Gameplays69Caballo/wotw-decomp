"""Particle / spawn / reset tests (0x8006B0E0 / 0x8006CD1C / 0x8006CE24): event at S+0x100 with four sets of five
particles (alive flag, lifetime 1..3, random floats), MGR = S+0x8000 with a spawn point table (W(+0x4F4) ->
S+0x20000) and the arena box W(+0x4F8) -> S+0x3000 of random floats."""
import struct


def f32(v):
    return struct.unpack(">I", struct.pack(">f", v))[0]


def setup(rng, S):
    C, M = S + 0x100, S + 0x8000
    p = [(0x801A5B44, M), (M + 0x4F4, S + 0x20000), (M + 0x4F8, S + 0x3000), (C + 0xC8, rng.randrange(1000))]
    for s in range(4):
        for k in range(5):
            q = C + s * 0x3FC + k * 0xCC
            p += [(q + 0xCD8, rng.choice([0, 1])), (q + 0xCDC, rng.choice([1, 2, 3]) << 24)]
            for o in (0xC18, 0xC1C, 0xC20, 0xC24, 0xC28, 0xC2C, 0xC30, 0xC38, 0xCE0):
                p.append((q + o, f32(rng.uniform(-10, 10))))
    for o in range(0, 0x18, 4):
        p.append((S + 0x3000 + o, f32(rng.uniform(-100, 100))))
    return p
