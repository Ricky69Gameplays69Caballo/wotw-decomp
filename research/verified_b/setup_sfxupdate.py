"""Csfx::UpdateEffects tests: sfx object at S+0x100 (per-player timers +0x78, breath flags +8 and ticks +0x18 near
the sequence edges, spin pairs +0xA0 / +0xA4, ambient ticks +0x1C around multiples of 20, boxes +0x20 / +0x2C /
+0x44, oscillator +0x5C / +0x60); MGR = S+0x8000 (player count, four players with active flag, state +0xB88C,
head +0xB4F0..+0xB4FC; camera W(+0x2D878) -> S+0x5000 with target +0x2F8; scenery W(+0x2D87C) -> S+0x6000 with
model table +0x20AC -> S+0x20000 (header S+0x4000); front end W(+0x518) -> S+0x7000 with arena byte +0x5BD)."""
import struct


def f32(v):
    return struct.unpack(">I", struct.pack(">f", v))[0]


TICKS = [0, 1, 2, 0x18, 0x19, 0x27, 0x28, 0x31, 0x32, 0x50, 0x51, 0x68, 0x69, 0x81, 0x82, 0x9F, 0xA0, 0x0A, 0x14, 0x1E]


def setup(rng, S):
    C, M = S + 0x100, S + 0x8000
    p = [(0x801A5B44, M), (M + 0x2D874, rng.randrange(5) << 24), (M + 0x2D878, S + 0x5000), (M + 0x2D87C, S + 0x6000),
         (M + 0x518, S + 0x7000), (S + 0x75BC, rng.choice([7, 7, 3]) << 16), (S + 0x80AC, S + 0x20000),
         (S + 0x402C, f32(rng.uniform(0.5, 2))),
         (C + 0x78, int.from_bytes(bytes(rng.choice([0, 1, 2, 9]) for _ in range(4)), "big")),
         (C + 0x18, int.from_bytes(bytes(rng.choice(TICKS) for _ in range(4)), "big")),
         (C + 0x1C, rng.choice([0, 1, 20, 40, 41, 60, 7]) << 16),
         (C + 0x5C, f32(rng.uniform(-3.5, 3.5))), (C + 0x60, f32(rng.choice([1.0, -1.0, 0.5])))]
    for k in range(8):
        p.append((S + 0x20000 + k * 0x9C, S + 0x4000))
    for j in range(3):
        p += [(C + 0x20 + 4 * j, f32(rng.uniform(-50, 50))), (C + 0x2C + 4 * j, f32(rng.uniform(-5, 5))),
              (C + 0x44 + 4 * j, f32(rng.uniform(-5, 5))), (S + 0x52F8 + 4 * j, f32(rng.uniform(-80, 80)))]
    for q in range(4):
        pl = M + q * 0xB400
        p += [(pl + 0xB8A8, rng.choice([0, 1, 1])), (pl + 0xB88C, rng.choice([0, 1, 1]) << 24),
              (C + 8 + 4 * q, rng.choice([0, 1])), (C + 0xA0 + 8 * q, f32(rng.uniform(-2, 2))),
              (C + 0xA4 + 8 * q, f32(rng.choice([0.0, 0.01, -0.01, rng.uniform(-0.1, 0.1)])))]
        for j in range(4):
            p.append((pl + 0xB4F0 + 4 * j, f32(rng.uniform(-40, 40))))
    return p
