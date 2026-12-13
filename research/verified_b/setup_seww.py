"""SE_WildWest twister tests. self = S+0x100 (0xD00 bytes): state 0..3 (+0xC4) with timers near their transitions
(+0x80 vs +0x84, 0xB3, 0x3B), cycle counter +0xC44 across the four lighting segments, wobble / angle, three texture ids
(+0x40) and debris ids (+0x48), five debris records (+0xC54..), camera focus ids, thunder / shake counters, 0..4 tumbleweed
objects (+4 count, +0xC records at S+0xE00, frames +0x18 near 0x72 / 0x78 / the end frame), twister position +0xC08 and
per-player caught records (+0x50 + 0xC*p: flag, timer near 0x3B / 0x167 / 0x1F3, angle). Manager at S+0x10000 with players
(active flag, position near the twister, rival list), the path table (MGR+0x4F4), the geometry table (MGR+0x1E8)."""
import struct


def setup(rng, S):
    f = lambda v: struct.unpack(">I", struct.pack(">f", v))[0]
    self, M = S + 0x100, S + 0x10000
    tw = [rng.uniform(-100, 100), rng.uniform(-10, 40), rng.uniform(-100, 100)]
    p = [(0x801A5B44, M), (M + 0x2D874, rng.randrange(1, 5) << 24), (M + 0x2D894, 0x55), (M + 0x2D878, S + 0x3400),
         (M + 0x2D89C, rng.choice([0, 0, 0, 1])), (M + 0x2D87C, S + 0x40000), (M + 0x2D888, S + 0x3600),
         (M + 0x4F4, S + 0x5000), (M + 0x1E8, S + 0x30000)]
    p.append((S + 0x5000 + 0x1C48, rng.randrange(1, 5) << 24))
    for k in range(4):
        pb = M + k * 0xB400
        p.append((pb + 0xB8A8, rng.choice([0, 1, 1])))
        near = rng.choice([0, 1, 2])
        for j, o in enumerate((-0x47E0, -0x47DC, -0x47D8)):
            d = rng.uniform(-10, 10) if near == 0 else rng.uniform(-70, 70) if near == 1 else rng.uniform(-200, 200)
            if j == 1:
                d = rng.choice([rng.uniform(-20, 0), rng.uniform(0, 250)])
            p.append((pb + 0x10000 + o, f(tw[j] + d)))
        nr = rng.randrange(3)
        p.append((pb + 0x10000 - 0x474E - 2, nr << 8))                      # rival count: byte at -0x474E (bits 8..15 of the word at -0x4750)
        for m in range(nr):
            other = M + rng.randrange(4) * 0xB400
            p.append((pb + 0x10000 - 0x474C + 4 * m, other))
            for o in range(3):
                p.append((other + 0x10000 - 0x4D00 + 4 * o, f(rng.uniform(-200, 200))))
    p.append((self + 0x80, rng.choice([0, 5, 0xB3, 0x3B, 9])))
    p.append((self + 0x84, rng.choice([1, 6, 10])))
    p.append((self + 0xC4, rng.choice([0, 1, 2, 2, 2, 3]) << 24))
    p.append((self + 0xC8, rng.choice([0, 1, 1])))
    p.append((self + 0xC44, rng.choice([0x9F, 0x10, 0x23, 0x30, 0x45, 0x50, 0x6B, 0x80, rng.randrange(0xA0)])))
    p.append((self + 0x48, (rng.randrange(4) << 24) | (rng.randrange(0x10000))))
    p.append((self + 0x4C, (rng.choice([0, 3, 5, 0x12, 0xFFFB, 0xFFFA, 0x11]) << 16) | rng.choice([0, 0x166, 0x10])))
    p.append((self + 0x4A - 2, (rng.randrange(0x10000) << 16) | rng.choice([0, 0x160, 5, 0xFFF0 & 0xFFFF])))
    p.append((self + 0x40, (rng.randrange(4) << 24) | (rng.randrange(4) << 16) | (rng.randrange(4) << 8)))
    for k in range(5):
        r = self + k * 0x14
        p.append((r + 0xC64, rng.choice([0x160, 5, 0x100]) & 0xFFFF))
        p.append((r + 0xC68, (rng.choice([0x160, 5, 0x100]) << 16) | rng.choice([0x160, 5])))
        p.append((r + 0xC6C, rng.choice([3, 10, 0x20]) << 16))
    p.append((self + 0xA0, (rng.choice([0xC7, 2]) << 24) | (rng.choice([0xC7, 3]) << 16) | rng.choice([0, 1, 5, 0x8000])))
    p.append((self + 0xA8, rng.choice([0, 1, 5]) << 16))
    n = rng.randrange(5)
    p += [(self + 4, n), (self + 0xC, S + 0xE00)]
    for k in range(n):
        end = rng.choice([0x79, 0x80, 0x73])
        p += [(S + 0xE00 + 0x20 * k + 8, end)]
        p.append((self + 0x18 + 4 * k, rng.choice([0x71, 0x77, end - 1, 3])))
    for j, o in enumerate((0xC08, 0xC0C, 0xC10)):
        p.append((self + o, f(tw[j])))
    for k in range(4):
        r = self + 0xC * k
        p.append((r + 0x50, rng.choice([0, 0, 1])))
        p.append((r + 0x54, rng.choice([0x3A, 0x3B, 0x50, 0x166, 0x167, 0x1F2, 0x1F3, 0x10]) << 16))
        p.append((r + 0x58, f(rng.uniform(0, 360))))
    for g in range(4):
        p.append((S + 0x30000 + g * 0x9C, S + 0x2F000))
    return p
