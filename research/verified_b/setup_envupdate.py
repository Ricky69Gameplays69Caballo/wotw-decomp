"""CEnvironment object update tests (0x80031FBC): environment at S, 50 objects (+0x22AC, 0x1BB0 each) with states
0..0xD, owner 0..3, modes 0..3, alpha / tick bytes near their thresholds, counters near the frame-based limits,
velocities (some slow), positions near the players and angles; type data S+0x58000 + t * 0x100 (solid word +0x70,
+0x6C, spin bits +0x7A, kind +0x7B 5..9, radius +0x7C, debris counts +0x80 / +0x81 0..3, impact sound +0x83, model
type +0x85); MGR = 0x80400000 (front end arena byte, player count, four players with active / alive words, position,
size class +0xB383; camera +0x2D878 -> S+0x59000)."""
import struct


def f32(v):
    return struct.unpack(">I", struct.pack(">f", v))[0]


def setup(rng, S):
    M = 0x80400000
    p = [(0x801A5B44, M), (M + 0x518, 0x80410000), (0x804105BC, rng.choice([0, 1, 2, 7, 8, 5]) << 16),
         (M + 0x2D874, rng.randrange(5) << 24), (M + 0x2D878, S + 0x59000), (M + 0x2D888, 0x2222),
         (M + 0x2D88C, 0x3333), (M + 0x2D894, 0x4444),
         (0x801A5C20, f32(rng.choice([-0.3, -1.0, 0.0]))), (0x801A5C24, f32(rng.choice([-0.2, -0.6])))]
    for j in range(3):
        p.append((S + 0x592F8 + 4 * j, f32(rng.uniform(-50, 50))))
    for pl_i in range(4):
        pl = M + 0x520 + pl_i * 0xB400
        p += [(pl + 0xB388, rng.choice([0, 1, 1])), (pl + 0xB38C, rng.choice([0, 1, 1])),
              (pl + 0xB380, rng.randrange(4))]
        for j in range(3):
            p.append((pl + 0xB300 + 4 * j, f32(rng.uniform(-6, 6))))
    for t in range(4):
        td = S + 0x58000 + t * 0x100
        p += [(td + 0x6C, rng.choice([0, 1])), (td + 0x70, rng.choice([0, 1])),
              (td + 0x78, (rng.choice([0, 0x41, 0x82, 0x1A, 0xC3, 0x5B, 0x99, 0x05, 0xCE]) << 8) | rng.choice([5, 6, 7, 8, 9, 2])),
              (td + 0x7C, rng.randrange(1, 8) << 24),
              (td + 0x80, (rng.randrange(4) << 24) | (rng.randrange(4) << 16) | rng.choice([0, 3, 5, 6, 0xFF, 0x90])),
              (td + 0x84, rng.choice([0, 6, 7, 8, 9]) << 16)]
    states = [0, 1, 2, 3, 3, 3, 4, 5, 6, 6, 6, 7, 7, 8, 9, 0xA, 0xB, 0xC, 0xD]
    for i in range(50):
        o = S + 0x22AC + i * 0x1BB0
        p += [(o + 0x1BA4, (rng.choice(states) << 24) | (rng.randrange(4) << 16) | rng.randrange(4)),
              (o + 0x1BA8, (rng.randrange(256) << 8) | rng.choice([0, 0, 1])),
              (o + 0x1BAC, (rng.choice([0, 1, 2, 3, 4, 5, 0x7A, 0x7E, 0x7F, 0x80]) << 24) |
               (rng.choice([0, 0x13, 0x14, 0x1E, 0x1F, 0x45, 0x46, 5]) << 16)),
              (o + 0x1BA0, rng.choice([0, 1, 29, 30, 59, 60, 61, 599, 600, 659, 660, 899, 900, rng.randrange(1000)])),
              (o + 0x1B94, S + 0x58000 + rng.randrange(4) * 0x100)]
        for j in range(3):
            p += [(o + 0x1B6C + 4 * j, f32(rng.uniform(-6, 6) if j != 1 else rng.choice([rng.uniform(-6, 6), -200.0]))),
                  (o + 0x1B60 + 4 * j, f32(rng.choice([0.0, 0.01, -0.01, -30.0, rng.uniform(-3, 3)]))),
                  (o + 0x1B78 + 4 * j, f32(rng.uniform(-180, 180)))]
    return p
