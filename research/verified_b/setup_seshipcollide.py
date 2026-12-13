"""Ship collision tests (0x80074920): event at S+0x100 with state +0x93AC 0..4, countdown +0x91D8 near the wave
edges, eight axis-aligned blast zones (+0x91DC, 0x30 apart: x0 / z0 / x1 / z1, mode word +0x18 = 0) placed around
the origin, per-player hit flags; the player record S+0x6000 (r4: player number 1..4, position +8) near the zones and
its motion S+0x6100 (r5); MGR = S+0x10000."""
import struct


def f32(v):
    return struct.unpack(">I", struct.pack(">f", v))[0]


def setup(rng, S):
    C = S + 0x100
    t = rng.choice([0x10, 0x37, 0x39, 0x3B, 0x3C, 0x3D, 0x45, 0x46, 0x7D, 0x81, 0x82, 0x83, 0xC8, 0xCC, 0xCD, 0xCE, 0x100])
    p = [(0x801A5B44, S + 0x10000), (C + 0x93AC, rng.choice([0, 2, 2, 3, 3, 4]) << 24), (C + 0x91D8, t),
         (C + 0x9376, rng.choice([0, 0, 0x01000000, 0x00010000])), (S + 0x6000, (rng.randrange(1, 5) << 24))]
    for z in range(8):
        cx, cz = rng.uniform(-6, 6), rng.uniform(-6, 6)
        r = C + 0x91DC + z * 0x30
        p += [(r, f32(cx - 2)), (r + 8, f32(cz - 2)), (r + 0xC, f32(cx + 2)), (r + 0x14, f32(cz + 2)), (r + 0x18, 0)]
    for j in range(3):
        p.append((S + 0x6008 + 4 * j, f32(rng.uniform(-8, 8))))
        p.append((S + 0x6100 + 4 * j, f32(rng.uniform(-3, 3))))
    return p
