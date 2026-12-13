"""CEnvironment::ActivateObject tests: environment at S (50 slots with states mostly busy, a random few free or all
busy); definition tables for types 0..3 in all five mode sets (kind byte +0x68 0..3, intact / damaged (-1 or index) /
8 debris / 8 alt-debris model indices 0..7); type data W(+0x58B0C) -> S+0x5C000 (0x88 per kind: solid +0x70,
+0x7B kind 6 / 9, +0x7C burst size, +0x7D signed height, +0x80 / +0x81 piece counts 0..3); geometry table +0x20F0
-> S+0x5D000; position S+0x5E000, angles S+0x5E010 (args give it or null); MGR = 0x80400000."""
import struct

SETS = [0x58B10, 0x58F48, 0x59380, 0x5959C, 0x597B8]


def f32(v):
    return struct.unpack(">I", struct.pack(">f", v))[0]


def setup(rng, S):
    p = [(0x801A5B44, 0x80400000), (S + 0x58B0C, S + 0x5C000), (S + 0x20F0, S + 0x5D000)]
    free = rng.choice([[], [rng.randrange(50)], [0], [49], [rng.randrange(50), rng.randrange(50)]])
    for i in range(50):
        o = S + 0x22AC + i * 0x1BB0
        p += [(o + 0x1BA4, (0 if i in free else rng.choice([1, 3, 5, 8, 0xD])) << 24),
              (o + 0x1B90, S + rng.choice(SETS) + rng.randrange(4) * 0x6C)]   # stale definition kept by modes > 4
    for base in SETS:
        for t in range(4):
            d = S + base + t * 0x6C
            p += [(d, rng.randrange(8)), (d + 4, rng.choice([0xFFFFFFFF, rng.randrange(8)])), (d + 0x68, rng.randrange(4) << 24)]
            p += [(d + 8 + 4 * k, rng.randrange(8)) for k in range(8)]
            p += [(d + 0x38 + 4 * k, rng.randrange(8)) for k in range(8)]
    for k in range(4):
        td = S + 0x5C000 + k * 0x88
        p += [(td + 0x70, rng.choice([0, 1])), (td + 0x78, (rng.choice([0, 6, 9]) << 0) | (rng.randrange(5) << 24)),
              (td + 0x7C, (rng.randrange(256) << 24) | (rng.choice([0, 3, 0xFD, 0x80, 0x7F]) << 16)),
              (td + 0x80, (rng.randrange(4) << 24) | (rng.randrange(4) << 16))]
    for j in range(3):
        p += [(S + 0x5E000 + 4 * j, f32(rng.uniform(-50, 50))), (S + 0x5E010 + 4 * j, f32(rng.uniform(-3, 3)))]
    return p


def args(rng):
    return rng.choice([0x81600000 + 0x5E010, 0])
