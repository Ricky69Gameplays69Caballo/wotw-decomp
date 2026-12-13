"""Effect add tests: effect state 0x801F7D64 (data bank +8 -> S+0x8000 or none with size +0xC, records +0x10 ->
S+0x1000 with count +0x28 0..3, pools +0x38 -> S+0x3000 with count +0x30 0..3), limit 0x801888B0 2..4; a sound bank
at S+0x400 whose models (+0x14 -> S+0x500, 0x34 each) have a scale +0x2C and a template pointer +0x20 -> word ->
S+0x700; pools match bank / model or not, with block size 0x40, header 0x10, free 0..2, flags S+0x3800 + k * 0x10
(some used) and base S+0x4000 + k * 0x400; a placement matrix at S+0x900 and per-effect data at S+0x980."""
import struct


def f32(v):
    return struct.unpack(">I", struct.pack(">f", v))[0]


def setup(rng, S):
    p = [(0x801F7D6C, rng.choice([S + 0x8000, 0])), (0x801F7D70, rng.choice([4, 8]) << 16), (0x801F7D74, S + 0x1000),
         (0x801F7D8C, rng.randrange(4)), (0x801F7D94, rng.randrange(4)), (0x801F7D9C, S + 0x3000),
         (0x801888B0, rng.randrange(2, 5)), (S + 0x414, S + 0x500), (S + 0x600, S + 0x700)]
    for m in range(3):
        p += [(S + 0x500 + m * 0x34 + 0x2C, f32(rng.uniform(0.5, 2))), (S + 0x500 + m * 0x34 + 0x20, S + 0x600)]
    for k in range(3):
        pl = S + 0x3000 + k * 0x20
        p += [(pl, rng.choice([S + 0x400, S + 0x400, S + 0x480])), (pl + 4, rng.randrange(3)), (pl + 0xC, 0x40),
              (pl + 0x10, 0x10), (pl + 0x14, rng.randrange(3)), (pl + 0x18, S + 0x3800 + k * 0x10), (pl + 0x1C, S + 0x4000 + k * 0x400),
              (S + 0x3800 + k * 0x10, rng.choice([0, 0x01000000, 0x01010000]))]
    for k in range(0, 0x40, 4):
        p += [(S + 0x900 + k, f32(rng.uniform(-5, 5))), (S + 0x700 + k, rng.randrange(1 << 32))]
    p += [(S + 0x980 + k, rng.randrange(1 << 32)) for k in range(0, 0x10, 4)]
    return p


def args(rng):
    return rng.choice([0, 0x81600980])
