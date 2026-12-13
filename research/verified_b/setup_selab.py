"""SE_Lab tests. The tick stub returns 0x1000; self = S+0x100 gets event / vent times around it (equal, +0x14, +0x28, inside
the active window or outside), state bytes, 0..4 animated objects (records at S+0x800: +4 first frame, +8 end frame) with
current frames at / near those, collision object at S+0x400 (player 0..3, radius, position) near a vent, and the manager
pointer redirected to scratch (S+0x10000) for the sound / pose / sfx pointers."""
import struct

T = 0x1000


def setup(rng, S):
    f = lambda v: struct.unpack(">I", struct.pack(">f", v))[0]
    self = S + 0x100
    M = S + 0x10000
    p = [(0x801A5B44, M), (M + 0x2D89C, rng.choice([0, 0, 1])), (M + 0x2D894, 0x1234), (M + 0x2D888, S + 0x3000),
         (M + 0x2D87C, S + 0x4000)]
    p.append((self + 4, (rng.choice([0, 1, 2]) << 24) | (rng.choice([0, 5, 0x28, 0x29, 0xFF]) << 16)))
    p.append((self + 8, rng.choice([T, T - 1, T + 5, T - 0x28])))
    for k in range(4):
        p.append((self + 0xC + 4 * k, (T - rng.choice([0, 0x14, 0x28, 1, 0x27, 0x30, -5])) & 0xFFFFFFFF))
    n = rng.randrange(5)
    p += [(self + 0x20, n), (self + 0x28, S + 0x800)]
    for k in range(n):
        a = S + 0x800 + 0x20 * k
        first, last = rng.randrange(10), rng.randrange(10, 20)
        p += [(a + 4, first), (a + 8, last)]
        p.append((self + 0x34 + 4 * k, rng.choice([first, last - 1, first + 3])))
        p.append((self + 0x54 + 4 * k, rng.choice([0, 1])))
    vents = [struct.unpack(">f", struct.pack(">I", 0))[0]]
    p.append((S + 0x400, rng.randrange(4) << 24))
    p.append((S + 0x404, f(rng.uniform(0, 300))))
    for o in range(3):
        p.append((S + 0x408 + 4 * o, f(rng.uniform(-300, 300))))
        p.append((S + 0x500 + 4 * o, f(rng.uniform(-20, 20))))
    return p
