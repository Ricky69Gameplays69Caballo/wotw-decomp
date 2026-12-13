"""CPlayerAnim::DoesAttackConnect tests: anim S+0x100 (opponent link +0x848 -> S+0x8000 -> opponent S+0x10000 (or
null), attacker player +0x834 = S+0x1C000, joint +0x89C -> S+0x8100, move data +0x84C -> S+0x8200, input +0x7DF0
-> S+0x8300; level +0x92C, previous level +0x92B, flags +0x7DFC, move kind +0x7E04, limb +0x7E05 and limb positions
+0x7D60); players with positions / radii close enough to hit or miss, guard / power-up / stun words, reaction flags
and carried / struck object indices 0..3 or 0x63; MGR = 0x80400000 (front end 0x80410000 with arena byte +0x5BD;
scenery +0x2D87C -> S+0x30000 whose objects have state bytes, positions and type data at S+0x5C000 + i * 0x100)."""
import struct


def f32(v):
    return struct.unpack(">I", struct.pack(">f", v))[0]


def vec(p, addr, rng, spread):
    for j in range(3):
        p.append((addr + 4 * j, f32(rng.uniform(-spread, spread))))


def setup(rng, S):
    A, O, Me, E, M = S + 0x100, S + 0x10000, S + 0x1C000, S + 0x30000, 0x80400000
    p = [(A + 0x848, S + 0x8000), (S + 0x8000, rng.choice([O] * 15 + [0])), (A + 0x834, Me), (A + 0x89C, S + 0x8100),
         (A + 0x84C, S + 0x8200), (A + 0x7DF0, S + 0x8300), (S + 0x8300, rng.choice([0, 0x20, 0xFF])),
         (S + 0x8200, (rng.randrange(4) << 8) | rng.choice([0, 1, 2, 3, 4, 9, 9])),
         (A + 0x928, (rng.randrange(1 << 24) << 8) | rng.choice([0, 1, 2])),           # previous level +0x92B
         (A + 0x92C, (rng.choice([0, 1, 2, 2, 3, 4, 5]) << 24) | rng.randrange(1 << 24)),  # level +0x92C
         (A + 0x7DFC, rng.choice([0, 4, 0x200, 0x204])),
         (A + 0x7E04, (rng.choice([0x1C, 0x1D, 3, 4, 5, 2, 6, 0x10]) << 24) | (rng.randrange(4) << 16)),
         (0x801A5B44, M), (M + 0x518, 0x80410000), (0x804105BC, rng.choice([3, 5, 7, 9, 10, 10, 11]) << 16),
         (M + 0x2D87C, E), (M + 0x2D888, 0x1234), (M + 0x2D894, 0x5678), (0x801A5C38, f32(rng.uniform(1, 20)))]
    spread = rng.choice([1.0, 4.0, 12.0])
    vec(p, S + 0x8100, rng, spread)
    for k in range(4):
        vec(p, A + 0x7D60 + 0xC * k, rng, spread)
    for pl in (O, Me):
        vec(p, pl + 0xB300, rng, spread)
        vec(p, pl + 0x86F0, rng, spread)
        vec(p, pl + 0x86FC, rng, spread)
        p += [(pl + 0xAFD0, f32(rng.uniform(0.5, 6))), (pl + 0x8738, rng.choice([0, 0x100, 0x1FF])),
              (pl + 0x87D8, rng.choice([0, 0, 1])), (pl + 0xB36C, rng.choice([0, 1, 2]) << 24),
              (pl + 0xB380, rng.randrange(256) << 8), (pl + 0xB3EC, rng.choice([0, 1]) << 24),
              (pl + 0x87AC, (rng.choice([0, 1, 2, 3, 0x63, 0x63]) << 24) | (rng.choice([0, 1, 2, 3, 0x63]) << 8)),
              (pl + 0xB2E8, f32(rng.uniform(-3, 3))), (pl + 0xB2F0, f32(rng.uniform(-3, 3))),
              (pl + 0xB3E0, rng.randrange(1 << 32)), (pl + 0x8730, rng.randrange(1 << 32))]
    for i in range(4):
        o = E + 0x22AC + i * 0x1BB0
        td = S + 0x5C000 + i * 0x100
        p += [(o + 0x1BA4, rng.choice([3, 3, 1, 5]) << 24), (o + 0x1B94, td),
              (td + 0x74, rng.randrange(0x40) << 16), (td + 0x78, rng.choice([2, 3, 0, 6])),
              (td + 0x84, rng.randrange(6) << 16)]
        vec(p, o + 0x1B6C, rng, spread)
    return p
