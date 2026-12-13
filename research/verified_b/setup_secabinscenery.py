"""Cabin scenery tests (0x8006D150): object at S+0x100 (vtable W(+0) -> S+0x3000 with this-adjust +0x18 and the
1-argument test stub +0x1C; busy flag +0xE4; storm start / gust times +0xC8 / +0xCC that the tick stub (100 / 200 /
300 / 7) may hit, started flag +0xC4; rock state +0xE8 0..4, shake index +0xA4 near 63, effects +0xC0 / +0xC1, seven
props from +0x34 with speeds +0x40 near their limits and axis bytes +0x42; two suit records from +0xEC with state
+0xB5C, drop time +0xB58, cooldowns +0xB5D / +0xB5E, scale / phase +0xB60 / +0xB64); MGR = S+0x8000 (reset flag
+0x2D89C) and the suit animation state at 0x801A5E18 (frame +0x2C40, lengths +0x2C48.., current animation +0x2C4E)."""
import struct

NONE = 0xC7
LIM = [15, 20, 18, 25, 17, 27, 23]          # per-prop limits at 0x801832E0


def f32(v):
    return struct.unpack(">I", struct.pack(">f", v))[0]


def setup(rng, S):
    C, M = S + 0x100, S + 0x8000
    times = [100, 200, 300, 7]
    p = [(0x801A5B44, M), (C, S + 0x3000), (S + 0x3018, rng.choice([0, 8]) << 16), (S + 0x301C, 0x80003108),
         (C + 0xE4, rng.choice([0, 0, 0, 1])), (C + 0xC4, rng.choice([0, 1, 1])), (C + 0xC8, rng.choice(times)),
         (C + 0xCC, rng.choice(times)), (C + 0xE8, rng.choice([0, 1, 1, 2, 3, 3, 4]) << 24),
         (C + 0xA4, rng.choice([0, 30, 62, 63]) << 24),
         (C + 0xC0, (rng.choice([NONE, 2]) << 24) | (rng.choice([NONE, 4]) << 16)),
         (M + 0x2D89C, rng.choice([0, 0, 1]))]
    for j in range(7):
        e = C + j * 0x10
        p += [(e + 0x40, (rng.choice([LIM[j], LIM[j], LIM[j] + 1, 0, 9, 255]) << 24) | (rng.randrange(4) << 8))]
        for k in range(3):
            p.append((e + 0x34 + 4 * k, f32(rng.uniform(-50, 50))))
    for i in range(2):
        r = C + 0xEC + i * 0xB68
        st = 0x801A5E18 + i * 0x2C54
        p += [(r + 0xB5C, (rng.choice([0, 1, 1, 1, 2]) << 24) | (rng.choice([0, 1, 59, 60, 61]) << 16) |
               (rng.choice([0, 1, 60, 200]) << 8)),
              (r + 0xB58, rng.choice(times)), (r + 0xB64, f32(rng.choice([0.0, 0.0002, 0.1, 0.4, 0.5, 0.6, 0.9, 1.6, 3.0, rng.uniform(0, 3)]))),
              (st + 0x2C40, f32(rng.uniform(0, 70))), (st + 0x2C48, (rng.randrange(1, 60) << 16) | rng.randrange(1, 60)),
              (st + 0x2C4C, (rng.randrange(1, 60) << 16) | (rng.randrange(3) << 8))]
    return p
