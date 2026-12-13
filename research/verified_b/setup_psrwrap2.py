"""Tests for psr_small_wrappers2.cpp: slot table 0x80208D1C (values 0..3); point x / z at S+0x100 / S+0x108 around 0
(signed zeros, NaN, infinities)."""
import struct

FLOATS = [0.0, -0.0, 1.0, -1.0, 1e-30, -1e-30, 5.5, -7.25, float("nan"), float("inf"), float("-inf")]


def f32(v):
    return struct.unpack(">I", struct.pack(">f", v))[0]


def setup(rng, S):
    p = [(0x80208D1C + 4 * i, rng.randrange(4)) for i in range(64)]
    p += [(S + 0x100, f32(rng.choice(FLOATS))), (S + 0x108, f32(rng.choice(FLOATS)))]
    return p
