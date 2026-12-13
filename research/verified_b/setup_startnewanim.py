"""CPlayerAnim::StartNewAnim tests: anim S+0x100 (player +0x834 = S+0x10000, opponent link +0x848 -> S+0x8000 ->
S+0x20000 or null, move data +0x84C -> S+0x8200 (player index 0..3, byte 1, byte 2, character 0..5 / 9), set table
+0x8C8, previous level +0x928, flags +0x7DFC built from the tested bits, current animation +0x7E04 0..0x4A, loop
words +0x7E24 / +0x7E28 / +0x7E2C / +0x7E30); player words (+0x87AD bonus 0..2, +0x87AF, +0x87D8, +0xB3E0 flags,
+0xB3F4 counter, +0xB3A0 -> S+0x2C000 or null); MGR = 0x80400000 (front end arena byte, player count and four
players' power words, round flag +0x2B0, +0x2D8D4, the four 0x38-byte slots at +0x2D520)."""
import struct


def f32(v):
    return struct.unpack(">I", struct.pack(">f", v))[0]


def setup(rng, S):
    A, Me, O, Q, M = S + 0x100, S + 0x10000, S + 0x20000, S + 0x2C000, 0x80400000
    flags = 0
    for bit in (0x20, 0x200, 0x400, 0x4000, 0x10, 0x100000, 0x80000, 0x10000, 1):
        if rng.random() < 0.4:
            flags |= bit
    who = rng.randrange(4)
    p = [(A + 0x834, Me), (A + 0x848, S + 0x8000), (S + 0x8000, rng.choice([O, O, 0])),
         (A + 0x84C, S + 0x8200), (S + 0x8200, (who << 24) | (rng.randrange(4) << 16) | (rng.randrange(4) << 8) |
                                   rng.choice([0, 1, 2, 3, 9, 9])),
         (A + 0x928, (rng.choice([0, 1, 2, 3, 4]) << 24) | rng.randrange(1 << 24)),
         (A + 0x7DFC, flags), (A + 0x7E00, rng.randrange(1 << 16) << 16 | rng.choice([0, 0, 5])),
         (A + 0x7E04, (rng.randrange(0x4B) << 24) | rng.randrange(1 << 24)),
         (A + 0x7E24, rng.choice([0, 1])), (A + 0x7E28, rng.choice([0, 1])), (A + 0x7E2C, rng.choice([0, 1])),
         (A + 0x7E30, rng.choice([0, 1])),
         (Me + 0x87AC, (rng.randrange(256) << 24) | (rng.choice([0, 1, 2, 2]) << 16) | (rng.randrange(256) << 8) |
                       rng.choice([7, 0, 3])),
         (Me + 0x87D8, rng.choice([0, 1])), (Me + 0xB3E0, rng.choice([0, 0x20, 0x8000, 0x8020, rng.randrange(1 << 32)])),
         (Me + 0xB3F4, rng.choice([0, 0, 1, 2]) << 24), (Me + 0xB3A0, rng.choice([Q, 0])),
         (Q + 0xB380, rng.choice([who, who ^ 1]) << 24), (O + 0xB36C, rng.choice([0, 1]) << 24),
         (Me + 0xAFD0, f32(rng.uniform(0.5, 5))),
         (0x801A5B44, M), (M + 0x518, 0x80410000), (0x804105BC, rng.choice([9, 7, 3]) << 16),
         (M + 0x2D874, rng.randrange(5) << 24), (M + 0x2B0, rng.choice([0, 0, 1])), (M + 0x2D8D4, rng.choice([0, 1])),
         (M + 0x2D884, 0x1111), (M + 0x2D888, 0x2222), (M + 0x2D894, 0x3333)]
    for j in range(3):
        p.append((Me + 0xAFD4 + 4 * j, f32(rng.uniform(-20, 20))))
    for i in range(4):
        pl = M + 0x520 + i * 0xB400
        p += [(pl + 0xB388, rng.choice([0, 0, 1])), (pl + 0xB3E8, rng.choice([0, 0, 5, 0xFFFF]))]
        p += [(M + 0x2D54C + i * 0x38, rng.choice([0, 1])), (M + 0x2D534 + i * 0x38, S + 0x40000 + i * 0x1000)]
    for k in range(0, 0x10, 4):
        p.append((A + 0x8C8 + k, rng.randrange(1 << 32)))
    return p
