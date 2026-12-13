"""Portrait control tests (0x80011E6C / 0x80011F2C): control at S+0x100 with a vtable (S+0x900, slot +0x20/+0x24 =
stub 0x80003100), character 0..5, frame 0..4, animation flags / counter near 20, MGR = S+0x8000 with the front end at
S+0x20000; the per-character "locked" table at 0x8017371A + c * 6 is set per case."""
import struct


def f32(v):
    return struct.unpack(">I", struct.pack(">f", v))[0]


def setup(rng, S):
    C, M, FE = S + 0x100, S + 0x8000, S + 0x20000
    ch = rng.randrange(6)
    p = [(0x801A5B44, M), (M + 0x518, FE), (C + 0x70, S + 0x900), (S + 0x920, rng.choice([0, 4]) << 16),
         (S + 0x924, 0x80003100), (C + 0x44, rng.choice([0, 1, 1, 1])), (C + 0x4C, rng.choice([0, 1])),
         (C + 0x724, rng.choice([0, 1, 1])), (C + 0x728, f32(rng.uniform(0.5, 1.5))),
         (C + 0x72C, f32(rng.uniform(0.5, 1.5))), (C + 0x730, f32(rng.uniform(-0.05, 0.05))),
         (C + 0x734, rng.choice([0, 5, 19, 20, 21])),
         (C + 0x738, (rng.randrange(4) << 24) | (ch << 16) | (rng.randrange(5) << 8)),
         (C + 0x73C, rng.choice([0, 0, 1]))]
    for c in range(6):
        a = 0x8017371A + c * 6
        p.append((a & ~3, rng.choice([0, 1, 1]) << (8 * (3 - (a & 3)))))
    return p
