"""Swarm update tests (0x800713C0): event at S+0x100 with the 75 members (+0x194, 0x2C each: position near the
origin, velocity, offset, speed limit, trail slot, state 0..3), the trail ring of 20 points (+0x44), trail head
+0x134, target player +0x138 (position MGR + p * 0xB400 + 0xB4F4 near the swarm), hit count +4 and swarm state
+0xF54 in 0..4; MGR = S+0x8000."""
import struct


def f32(v):
    return struct.unpack(">I", struct.pack(">f", v))[0]


def setup(rng, S):
    C, M = S + 0x100, S + 0x8000
    pl = rng.randrange(4)
    p = [(0x801A5B44, M), (C + 4, rng.choice([0, 0, 1, 10, 40, 80])),
         (C + 0x134, rng.randrange(256) << 24), (C + 0x138, pl << 24),
         (C + 0xF54, rng.choice([0, 1, 2, 3, 3, 4]) << 24)]
    ctr = [rng.uniform(-5, 5) for _ in range(3)]
    for j in range(3):
        p.append((M + pl * 0xB400 + 0xB4F4 + 4 * j, f32(ctr[j] + rng.uniform(-2, 2))))
    for k in range(20):
        for j in range(3):
            p.append((C + 0x44 + k * 0xC + 4 * j, f32(ctr[j] + rng.uniform(-15, 15))))
    for n in range(75):
        e = C + 0x194 + n * 0x2C
        for j in range(3):
            p += [(e + 4 * j, f32(ctr[j] + rng.choice([rng.uniform(-4, 4), rng.uniform(-30, 30)]))),
                  (e + 0xC + 4 * j, f32(rng.choice([0.0, rng.uniform(-0.2, 0.2), rng.uniform(-3, 3)]))),
                  (e + 0x18 + 4 * j, f32(rng.uniform(-2, 2)))]
        p += [(e + 0x24, f32(rng.uniform(0.5, 10))), (e + 0x28, (rng.randrange(256) << 24) | (rng.choice([0, 1, 1, 2, 3]) << 16))]
    return p
