"""Random well-scaled 4x4 float matrices at S+0x100 (and S+0x200), occasionally singular (a repeated row)."""
import struct


def setup(rng, S):
    p = []
    for base in (S + 0x100, S + 0x200):
        v = [rng.uniform(-4, 4) for _ in range(16)]
        if rng.random() < 0.1: v[4:8] = v[0:4]
        p += [(base + 4 * i, struct.unpack(">I", struct.pack(">f", x))[0]) for i, x in enumerate(v)]
    return p
