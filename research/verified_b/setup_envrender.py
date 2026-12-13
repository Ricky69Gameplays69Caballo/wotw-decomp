"""CEnvironment::RenderObjects tests: environment at S+0x100 (geometry table +0x20F0 -> S+0x59000 whose entries point
at the header S+0x5B000), its 50 objects (+0x22AC, 0x1BB0 each) with states from every branch, owner 0..3, mode
byte, alpha / tick bytes, type data (+0x1B94 -> S+0x5A000 + t * 0x100: +4 word, +0x7B, +0x80 / +0x81 piece counts
0..2, +0x85) and model headers for the intact / damaged models and debris pieces; MGR at 0x80400000 (front end +0x518
-> 0x80410000 with arena +0x5BD, environment link +0x2D87C, players' broken-model flags +0x8CC8)."""
import struct

STATES = [0, 1, 2, 2, 3, 4, 5, 5, 6, 7, 8, 9, 9, 0xA, 0xB, 0xC, 0xD, 0xE]


def f32(v):
    return struct.unpack(">I", struct.pack(">f", v))[0]


def setup(rng, S):
    E, M, HDR = S + 0x100, 0x80400000, S + 0x5B000
    p = [(0x801A5B44, M), (M + 0x518, 0x80410000), (0x804105BC, rng.choice([5, 7, 9, 0xB, 3]) << 16),
         (M + 0x2D87C, E), (E + 0x20F0, S + 0x59000), (HDR + 0x2C, f32(rng.uniform(0.5, 2)))]
    for q in range(4):
        p.append((M + q * 0xB400 + 0x8CC8, rng.choice([0, 1])))
    for k in range(8):
        p.append((S + 0x59000 + k * 0x9C, HDR))
    for t in range(4):
        T = S + 0x5A000 + t * 0x100
        p += [(T + 4, rng.choice([0, 1])), (T + 0x78, rng.choice([0, 6])), (T + 0x80, (rng.randrange(3) << 24) | (rng.randrange(3) << 16)),
              (T + 0x84, rng.choice([0, 6, 7, 9]) << 16)]
    for i in range(50):
        o = E + 0x22AC + i * 0x1BB0
        tick = rng.choice([0, 5, 0x13, 0x14, 0x20, 0x27, 0x28, 0x2D, 0x40, 0xFF, rng.randrange(256), rng.randrange(256)])
        p += [(o + 0x1BA4, (rng.choice(STATES) << 24) | (rng.randrange(4) << 16) | rng.choice([0, 3])),
              (o + 0x1BAC, (rng.randrange(0x80) << 24) | (tick << 16)), (o + 0x1B94, S + 0x5A000 + rng.randrange(4) * 0x100),
              (o + 0x750, HDR), (o + 0x7EC, HDR), (o, HDR), (o + 0x9C, HDR), (o + 0x888, HDR), (o + 0x924, HDR)]
        for j in range(3):
            p.append((o + 0x1B78 + 4 * j, f32(rng.uniform(-3, 3))))
    return p
