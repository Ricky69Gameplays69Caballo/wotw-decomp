"""Swarm leader tests (0x80071E5C): event at S+0x100 (state +0xF54 in 0..5, phase +0x14, position +0x20, velocity
+0x2C, direction +0x38, count +4 around 99, trail head +0x134 in 0..19, target player +0x138); MGR = S+0x8000 with
camera W(+0x2D878) -> S+0x4000, player count, four players (active flag, position +0xB4F4 near the leader or far,
attack position +0xB814)."""
import struct


def f32(v):
    return struct.unpack(">I", struct.pack(">f", v))[0]


def setup(rng, S):
    C, M = S + 0x100, S + 0x8000
    p = [(0x801A5B44, M), (M + 0x2D878, S + 0x4000), (M + 0x2D874, rng.randrange(5) << 24),
         (C + 0xF54, rng.choice([0, 1, 2, 2, 2, 3, 4, 4, 5]) << 24), (C + 4, rng.choice([0, 50, 99, 100, 300])),
         (C + 0x14, f32(rng.uniform(-400, 400))), (C + 0x134, rng.randrange(20) << 24), (C + 0x138, rng.randrange(4) << 24)]
    lead = [rng.uniform(-30, 30), rng.choice([rng.uniform(-30, 30), rng.uniform(70, 120)]), rng.uniform(-30, 30)]
    for j in range(3):
        p += [(C + 0x20 + 4 * j, f32(lead[j])), (C + 0x2C + 4 * j, f32(rng.uniform(-2, 2))),
              (C + 0x38 + 4 * j, f32(rng.uniform(-1, 1))), (S + 0x4000 + 0x2F8 + 4 * j, f32(rng.uniform(-50, 50)))]
    for q in range(4):
        pl = M + q * 0xB400
        p.append((pl + 0xB8A8, rng.choice([0, 1, 1])))
        for j in range(3):
            p += [(pl + 0xB4F4 + 4 * j, f32(lead[j] + rng.choice([rng.uniform(-3, 3), rng.uniform(-30, 30), rng.uniform(-300, 300)]))),
                  (pl + 0xB814 + 4 * j, f32(rng.uniform(-50, 50)))]
    return p
