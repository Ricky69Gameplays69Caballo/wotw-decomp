"""CPlayerAnim::Process tests: anim S+0x100 (player +0x834 = S+0x10000, opponent link +0x848 -> S+0x8100 -> S+0x2C000
or null, input +0x7DF0 -> S+0x8200, move data +0x84C -> S+0x8300, facing +0x8A0 -> S+0x8400; flag word +0x7DFC,
frame clock +0x7DEC within the animation length +0x7DFA (1..40), hit-stop +0x7DE8, current animation 0..0x4A, timers
and counters near their edges); velocity argument S+0x8000; player and opponent state words; MGR = 0x80400000 (front
end flags, arena 0..7, player count, team bytes, hazard table +0x2D888 -> S+0x40000, four team slots at +0x2D520
pointing at the two players, pads)."""
import struct


def f32(v):
    return struct.unpack(">I", struct.pack(">f", v))[0]


def bits(rng, choices, p=0.35):
    v = 0
    for b in choices:
        if rng.random() < p:
            v |= b
    return v


def setup(rng, S):
    A, Me, O, Q, M = S + 0x100, S + 0x10000, S + 0x2C000, S + 0x20000, 0x80400000
    frames = rng.choice([1, 2, 8, 20, 40])
    p = [(A + 0x834, Me), (A + 0x848, S + 0x8100), (S + 0x8100, rng.choice([O, O, 0])),
         (A + 0x7DF0, S + 0x8200), (S + 0x8200, bits(rng, [2, 4, 8, 0x10, 0x40, 0x100, 0x200, 0x400, 0x800], 0.3)),
         (A + 0x84C, S + 0x8300), (S + 0x8300, (rng.randrange(4) << 24) | (rng.choice([0, 1, 1, 2]) << 16) |
                                   (rng.randrange(4) << 8) | rng.choice([0, 1, 2, 9, 9])),
         (A + 0x8A0, S + 0x8400),
         (A + 0x7DFC, bits(rng, [1, 2, 8, 0x10, 0x20, 0x40, 0x800, 0x3000, 0x20000, 0x40000])),
         (A + 0x7DEC, f32(rng.choice([0.0, frames - 1.0, frames - 0.5, frames + 0.0, rng.uniform(0, frames), 0.9, 2.5, 30.0]))),
         (A + 0x7DF8, (rng.randrange(1 << 16) << 16) | frames),
         (A + 0x7DE8, f32(rng.choice([0.0, 0.5, 1.0, -1.0]))),
         (A + 0x7E00, (rng.randrange(1 << 16) << 16) | rng.choice([0, 1, 5, 0x8000])),
         (A + 0x7E04, (rng.choice([rng.randrange(0x4B)] * 6 + [6, 6, 7, 0x40, 0x3D, 0x31, 0x32, 0xC, 0xD, 0x48, 0x36, 0x3A, 9, 0x4B, 0x14, 0x10]) << 24) | (rng.randrange(256) << 16) | (rng.choice([0, 0, 1, 2]) << 8)),
         (A + 0x7E08, rng.choice([0, 1, 2, 0xFFFF]) << 16), (A + 0x7E24, rng.choice([0, 1])), (A + 0x7E30, rng.choice([0, 1])),
         (A + 0x944, rng.choice([0, 1, 2, 0xFFFF]) << 16), (A + 0x938, rng.choice([0, 1])),
         (A + 0x1C40, rng.randrange(frames + 2) << 16),
         (A + 0x928, (rng.randrange(256) << 24) | (rng.choice([0, 1]) << 16) | (rng.choice([0, 1, 2, 3, 30]) << 8)),
         (A + 0x93C, (rng.choice([0, 1, 2]) << 24) | (rng.choice([0, 0, 1, 2]) << 8) | rng.choice([0, 1, 0xFF])),
         (A + 0x940, (rng.randrange(4) << 24) | (rng.randrange(6) << 16)),
         (A + 0x924, rng.randrange(1 << 32) & 0xFFFFFF00 | rng.randrange(8)),
         (Me + 0xB390, (rng.randrange(1 << 16) << 16) | (rng.randrange(4) << 8)),          # effect count +0xB392 (3 slots before +0x848)
         (Me + 0xB3E0, bits(rng, [4, 0x20, 0x40, 0x800, 0x2000, 0x8000, 0x200000], 0.25)),
         (Me + 0xB370, rng.choice([0, 0, 1, 2]) << 16), (Me + 0xB380, rng.randrange(1 << 16)),
         (Me + 0xB36C, rng.choice([0, 1, 2]) << 24), (Me + 0xB3A8, Q), (Me + 0xAFF8, rng.choice([0, 0x1000, 0x1010, 0x10])),
         (Me + 0xB3EC, rng.choice([0, 1]) << 24), (Me + 0x87D8, rng.choice([0, 1])),
         (Me + 0xB31C, f32(rng.choice([0.0, -5.0, 5.0, 50.0, -50.0]))), (Me + 0xAFCC, rng.randrange(1 << 32)),
         (O + 0x8740, rng.choice([0x11, 6, 0xE, 0x4B, 0x17, 9, 3, 3, 3]) << 24),
         (O + 0xB3E0, rng.choice([0, 0x800, 0x40000, 0x1])), (O + 0xB3EC, rng.choice([0, 1]) << 24),
         (Me + 0x8740, rng.choice([6, 3]) << 24),
         (0x801A5B44, M), (M + 0x518, 0x80410000),
         (0x804105BC, (rng.randrange(8) << 16) | (rng.choice([0, 1]) << 8) | rng.choice([0, 2])),
         (0x804105CC, rng.choice([0, 0, 1])),
         (M + 0x2D874, (rng.randrange(5) << 24) | (rng.randrange(5) << 16)),
         (M + 0xB8A0, rng.randrange(4)), (M + 0x16CA0, rng.randrange(4)),
         (M + 0x2D888, S + 0x40000), (M + 0x2D88C, 0x5555), (M + 0x2D87C, 0x6666), (M + 0x2D878, 0x7777),
         (M + 0x2D894, 0x8888), (M + 0x4FC, 0x9999), (0x8017CDC0, rng.choice([0, 3, 4]))]
    for j in range(3):
        p += [(S + 0x8000 + 4 * j, f32(rng.choice([0.0, rng.uniform(-3, 3), -50.0]))),
              (S + 0x8400 + 4 * j, f32(rng.uniform(-1, 1))),
              (Me + 0xB2DC + 4 * j, f32(rng.uniform(-1, 1))), (Me + 0xAFEC + 4 * j, f32(rng.uniform(-1, 1)))]
    for k in range(4):
        p += [(S + 0x400D8 + 4 * k, rng.choice([0, 1])), (Me + 0xB394 + 4 * k, rng.randrange(1 << 32)),
              (M + 0x2D520 + k * 0x38, rng.choice([0, 1, 2, 3]) << 16),
              (M + 0x2D528 + k * 0x38, Me), (M + 0x2D52C + k * 0x38, O), (M + 0x2D530 + k * 0x38, O),
              (M + 0x2D548 + k * 0x38, rng.choice([0, 0, 1])),
              (M + 0x520 + k * 0xB400 + 0xB388, rng.choice([0, 1])), (M + 0x520 + k * 0xB400 + 0xB3A0, rng.choice([O, 0])),
              (M + k * 0xB400 + 0xB90C, rng.choice([0, 1]) << 24), (M + k * 0xB400 + 0xB8A4, rng.randrange(4) << 24)]
    return p
