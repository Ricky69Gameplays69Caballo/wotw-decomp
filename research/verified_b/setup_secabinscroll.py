"""Cabin scroll / wall tests (0x8006A8AC / 0x8006AC60): event at S+0x100 (geometry indices 0..3, scroll amounts at
or away from their end positions, state 0..3, wall position +0x1C10, effect bytes), MGR = S+0x8000 (geometry table
S+0x20000, sfx object S+0x6000 with per-player hit flags +0x88, camera S+0x9000, 0..4 players with push flags),
object at S+0x2000 (player 1..4, radius, position) and offset at S+0x2100."""
import struct


def f32(v):
    return struct.unpack(">I", struct.pack(">f", v))[0]


def setup(rng, S):
    C, M, O = S + 0x100, S + 0x8000, S + 0x2000
    p = [(0x801A5B44, M), (M + 0x1E8, S + 0x20000), (M + 0x2D888, S + 0x6000), (M + 0x2D878, S + 0x9000),
         (M + 0x2D874, rng.randrange(5) << 24),
         (C + 0x1D8, (rng.randrange(4) << 16) | (rng.randrange(4) << 8) | rng.randrange(4)),
         (C + 0x1DC, int.from_bytes(bytes(rng.randrange(4) for _ in range(4)), "big")),
         (C + 0x2DC, (rng.choice([0x2900, 0x100, 0]) << 16) | rng.choice([0x5000, 0x10, 0])),
         (C + 0x2E0, (rng.choice([0x5000, 0x10]) << 16) | rng.choice([0x6000, 0x5000, 0x20])),
         (C + 0x2E4, (rng.choice([0x2000, 0x5000, 0x30]) << 16) | rng.choice([0x5000, 0x40])),
         (C + 0x1C14, rng.choice([0, 2, 2, 2, 3]) << 24), (C + 0x1C10, f32(rng.uniform(-20, 20))),
         (C + 0x310, (rng.choice([0xC7, 3]) << 24) | (rng.choice([0xC7, 5]) << 16)),
         (O, rng.randrange(1, 5) << 24), (O + 4, f32(rng.uniform(1, 15)))]
    for i in range(3):
        p.append((O + 8 + 4 * i, f32(rng.uniform(-60, 60))))
        p.append((S + 0x2100 + 4 * i, f32(rng.uniform(-30, 30))))
    for k in range(4):
        p += [(S + 0x6088 + 4 * k, rng.choice([0, 0, 1])), (M + k * 0xB400 + 0xB8A8, rng.choice([0, 1]))]
    return p
