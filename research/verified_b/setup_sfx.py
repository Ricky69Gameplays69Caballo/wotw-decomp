"""CSfx::CreateEffect tests. self = S+0x1000 (per-player counters / slots / busy flags randomised, slot bytes often 0x63),
pos = S+0x200, mat = S+0x300 (random floats), data = S+0x400. The PSR manager pointer (0x801A5B44) is redirected to
M = S+0x10000: per-player entity index bytes at M+0x8CCC+p*0xB400 (0..1 or 0x63), entity table at M+0x2D87C -> S+0x48000
(records of 0x1BB0, type byte at +0x1BA4+0x22AC, position at +0x1B6C+0x22AC, info pointer at +0x1B94+0x22AC -> S+0x5F000),
geometry array pointer M+0xF8 -> S+0x58000."""
import struct


def setup(rng, S):
    p = []
    M = S + 0x10000

    def f(v):
        return struct.unpack(">I", struct.pack(">f", v))[0]

    for o in range(0, 0x100, 4):
        p.append((S + 0x1000 + o, rng.choice([0, 0, 0x01020304, 0x63636363, 0x06030201, rng.getrandbits(32), 0x05050505, 0x04030201])))
    for o in range(0, 0x40, 4):
        p.append((S + 0x200 + o, f(rng.uniform(-50, 50))))
        p.append((S + 0x300 + o, f(rng.uniform(-1, 1))))
    for o in range(0, 0x200, 4):
        p.append((S + 0x400 + o, rng.choice([f(rng.uniform(-5, 5)), rng.getrandbits(8), 0])))
    p.append((S + 0x400 + 0x19C, rng.choice([0, 1, 2, 3, 6, 7, 5]) << 16 | rng.getrandbits(16) & 0xFF00FFFF))
    p.append((0x801A5B44, M))
    p.append((M + 0x2D878, S + 0x5E000))
    for o in range(0x2F8, 0x304, 4):
        p.append((S + 0x5E000 + o, f(rng.uniform(-100, 100))))
    p.append((M + 0x2D880, S + 0x5A000))                          # effect anchor object
    for o in list(range(0xC00, 0xC40, 4)) + list(range(0x1C00, 0x1C20, 4)):
        p.append((S + 0x5A000 + o, f(rng.uniform(-30, 30))))
    p.append((S + 0x5A000 + 0xC3C, rng.randrange(0, 360)))
    p.append((M + 0x518, S + 0x5D000))
    p.append((S + 0x5D000 + 0x5BC, rng.choice([0, 0xC, 3]) << 16))
    for k in range(4):
        base = M + k * 0xB400
        p.append((base + 0xB8A0, rng.choice([9, 0, 1, 2, 3, 7, 10])))          # player state / character byte at +0xB8A3
        p.append((base + 0xB900, rng.choice([0, 0x40, rng.getrandbits(32)])))  # player flags
        p.append((base + 0x129C, S + 0x5C000 + k * 0x200))                       # model matrix pointers
        p.append((base + 0x17BC, S + 0x5C100 + k * 0x200))
        p.append((base + 0xB4F0, f(rng.uniform(0, 3))))
        for o in range(0, 0x40, 4):
            p.append((S + 0x5C000 + k * 0x200 + o, f(rng.uniform(-2, 2))))
            p.append((S + 0x5C100 + k * 0x200 + o, f(rng.uniform(-2, 2))))
        for o in range(0, 0x20, 4):                                             # player position block (+0xB814..)
            p.append((base + 0xB800 + o, f(rng.uniform(-50, 50))))
            p.append((base + 0xB4E0 + o, f(rng.uniform(-50, 50))))
    for k in range(4):
        p.append((M + 0x8CCC + k * 0xB400 & ~3, rng.choice([0x00000000, 0x01010101, 0x63636363]) ))
    p.append((M + 0x2D87C, S + 0x48000))
    p.append((M + 0xF8, S + 0x58000))
    for g in range(4):                                            # geometry records -> model header with a size at +0x2C
        p.append((S + 0x58000 + g * 0x9C, S + 0x57000 + g * 0x40))
        p.append((S + 0x57000 + g * 0x40 + 0x2C, f(rng.uniform(0.1, 5))))
    for e in range(2):
        b = S + 0x48000 + e * 0x1BB0 + 0x22AC
        p.append((b + 0x1BA4, rng.choice([3, 6, 1]) << 24))
        for o in range(0, 12, 4):
            p.append((b + 0x1B6C + o, f(rng.uniform(-100, 100))))
        p.append((b + 0x1B94, S + 0x5F000 + e * 0x100))
        p.append((S + 0x5F000 + e * 0x100 + 0x7C, rng.getrandbits(32)))
    return p
