"""Ship helper tests (0x80074404 / 0x800745A0 / 0x800747F4): event at S+0x100 (three sails at +0x309C strides, sail
models +0x93A3.., lifts +0x93A6.. at 0x1000 or other, camera effects +0x9374 / +0x9375, animation list +0x9384 count
0..2 with records +0x9390 -> S+0xA000), MGR = S+0x10000 (geometry table +0x1E8 -> S+0x20000, spawn block +0x4F8 ->
S+0xA100, four players with active flags, player count) and the vertex block S+0x9800 the mesh iterator points at."""
import struct

NONE = 0xC7


def f32(v):
    return struct.unpack(">I", struct.pack(">f", v))[0]


def setup(rng, S):
    C, M = S + 0x100, S + 0x10000
    m = [rng.randrange(8) for _ in range(3)]
    lift = [rng.choice([0x1000, 0x1000, rng.randrange(1 << 16)]) for _ in range(3)]
    p = [(0x801A5B44, M), (M + 0x1E8, S + 0x20000), (M + 0x4F8, S + 0xA100),
         (C + 0x9374, (rng.choice([NONE, 3]) << 24) | (rng.choice([NONE, 5]) << 16) | rng.randrange(1 << 16)),
         (C + 0x93A0, (rng.randrange(1 << 24) << 8) | m[0]), (C + 0x93A4, (m[1] << 24) | (m[2] << 16) | lift[0]),
         (C + 0x93A8, (lift[1] << 16) | lift[2]), (C + 0x93AC, rng.randrange(256) << 24),
         (C + 0x91D8, rng.randrange(1 << 32)),
         (C + 0x9384, rng.randrange(3)), (C + 0x9390, S + 0xA000),
         (M + 0x2D874, rng.randrange(5) << 24)]
    for k in range(6):
        p.append((S + 0xA100 + 4 * k, f32(rng.uniform(-50, 50))))
    for k in range(3):
        p.append((S + 0xA004 + 0x20 * k, rng.randrange(1 << 32)))
    for i in range(3):
        p.append((C + 0x309C + i * 0x309C, rng.choice([0, 1])))
    for q in range(4):
        p.append((M + q * 0xB400 + 0xB8A8, rng.choice([0, 1])))
    for v in range(8):
        p.append((S + 0x9800 + 4 * v, rng.randrange(1 << 32)))
    return p
