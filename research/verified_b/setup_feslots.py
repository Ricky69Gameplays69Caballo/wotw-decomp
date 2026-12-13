"""Slot selector tests (0x80011730 / 0x800118A8): control at S+0x100 (visible / highlighted / wide flags, team 0..3,
state 0..5), MGR = S+0x8000 with the front end at S+0x20000 whose team member counts (+0x564 + t * 0x17) are 0..7,
and the shared pulse at 0x801736DC (exactly 1.0 or -1.0) with its step counter near 0 / 15."""
import struct


def f32(v):
    return struct.unpack(">I", struct.pack(">f", v))[0]


def setup(rng, S):
    C, M, FE = S + 0x100, S + 0x8000, S + 0x20000
    p = [(0x801A5B44, M), (M + 0x518, FE), (0x801A5BFC, rng.choice([0, 1])),
         (C + 0x3C, f32(rng.uniform(0, 600))), (C + 0x40, f32(rng.uniform(0, 400))),
         (C + 0x44, rng.choice([0, 1, 1, 1])), (C + 0x4C, rng.choice([0, 1])),
         (C + 0x2B4, (rng.randrange(4) << 24) | (rng.choice([0, 0, 1, 2]) << 16)), (C + 0x2B8, rng.choice([0, 1])),
         (0x801736DC, f32(rng.choice([1.0, 1.0, -1.0, 0.25]))),
         (0x801736E0, rng.choice([0, 1, 14, 15, 0x19, 0xFF]) << 24)]
    for t in range(4):
        a = FE + 0x564 + t * 0x17
        p.append((a & ~3, rng.getrandbits(32)))
        p.append(((a & ~3) + 4, rng.getrandbits(32)))
    for t in range(4):
        a = FE + 0x564 + t * 0x17
        p.append((a & ~3, (rng.randrange(8) << (8 * (3 - (a & 3)))) | 0))
    return p
