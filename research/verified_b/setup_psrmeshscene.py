"""Scene mesh pass tests: scene at S+0x100 (model count 0..3, model table +8 -> S+0x20000 whose entries point at
headers S+0x4000 + m * 0x40 with 0..3 meshes at S+0x5000 + m * 0x100), each mesh's data (+0 -> S+0x6000 + k * 0x20)
with type byte (+8 -> one byte of S+0x7000) 1 or other; animated object at S+0x200 (state +0xC4, mesh +0x134 ->
S+0x9000)."""
import struct


def f32(v):
    return struct.unpack(">I", struct.pack(">f", v))[0]


def setup(rng, S):
    p = [(S + 0x100, rng.randrange(4)), (S + 0x108, S + 0x20000), (S + 0x7000, 0x01020100)]
    for m in range(3):
        hdr = S + 0x4000 + m * 0x40
        p += [(S + 0x20000 + m * 0x9C, hdr), (hdr + 0x24, rng.randrange(4)), (hdr + 0x20, S + 0x5000 + m * 0x100)]
        for k in range(3):
            d = S + 0x6000 + (m * 3 + k) * 0x20
            p += [(S + 0x5000 + m * 0x100 + k * 0x18, d), (d + 8, S + 0x7000 + rng.randrange(4))]
    a = S + 0x200 + 0xC4
    p += [(S + 0x200 + 0x134, S + 0x9000), (a + 0x18, f32(rng.uniform(0, 1))), (a + 0x1C, rng.randrange(1 << 32)),
          (a + 0x20, rng.randrange(1 << 32)), (a + 0x24, rng.choice([0xFF, 0, 3]) << 24)]
    return p
