"""Frustum tests: a plane at S+0x100 (random, zero, or with NaN components) and the six planes at 0x801F93A0
(random signs, zeros and NaN) that the plane builder stub leaves in place."""
import struct


def f32(v):
    return struct.unpack(">I", struct.pack(">f", v))[0]


def setup(rng, S):
    pick = lambda: rng.choice([f32(rng.uniform(-5, 5)), 0, 0x80000000, 0x7FC00000, f32(rng.uniform(-5, 5))])
    p = []
    zero = rng.random() < 0.15
    for j in range(4):
        p.append((S + 0x100 + 4 * j, 0 if zero else pick()))
    for k in range(6):
        for j in range(4):
            p.append((0x801F93A0 + k * 16 + 4 * j, pick()))
    return p
