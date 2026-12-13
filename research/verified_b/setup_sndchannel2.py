"""Sound channel setter tests: voice list 0x80254B78 with 0..4 voices (count 0x80259F3C) whose handles (+0xC) are
plain values; the lookup stub returns the channel S+0x100 (voices +0x2C, voice count +0x6C 0..4, mix levels
+0x120)."""
import struct


def f32(v):
    return struct.unpack(">I", struct.pack(">f", v))[0]


def setup(rng, S):
    p = [(0x802613A0 - 0x7464, rng.randrange(5)), (S + 0x16C, rng.randrange(5))]
    for k in range(4):
        v = S + 0x200 + k * 0x20
        p += [(0x80254B78 + 4 * k, v), (v + 0xC, rng.randrange(8)), (S + 0x12C + 4 * k, S + 0x800 + k * 0x40),
              (S + 0x220 + 4 * k, f32(rng.uniform(0, 1)))]
    return p


def args(rng):
    return rng.choice([0xFFFFFFFF, 3])
