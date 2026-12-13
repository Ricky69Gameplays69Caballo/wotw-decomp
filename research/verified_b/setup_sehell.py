"""Hell update tests (0x8006DDF0): event at S+0x100 (animation list 0..2 records at S+0x3000, per-player caught flag,
hold timer 1..2, effect byte), MGR = S+0x8000 with four spawn points (W(+0x4BC + c * 4) -> S+0x3400 + c * 0x10), and
four players (active flag +0xB8A8, height +0xB818 above / below the pit, opponent list +0xB8B2 / +0xB8B4 pointing at
the other players, whose positions +0xB2F4 are near the spawn points or far)."""
import struct


def f32(v):
    return struct.unpack(">I", struct.pack(">f", v))[0]


def setup(rng, S):
    C, M = S + 0x100, S + 0x8000
    p = [(0x801A5B44, M), (C + 8, rng.randrange(3)), (C + 0x14, S + 0x3000)]
    pts = [[rng.uniform(-50, 50) for _ in range(3)] for _ in range(4)]
    for c in range(4):
        p.append((M + 0x4BC + 4 * c, S + 0x3400 + c * 0x10))
        for j in range(3):
            p.append((S + 0x3400 + c * 0x10 + 4 * j, f32(pts[c][j])))
    for k in range(2):
        p += [(C + 0x18 + 4 * k, rng.randrange(5)), (S + 0x3000 + 0x20 * k + 4, 0), (S + 0x3000 + 0x20 * k + 8, rng.randrange(1, 6))]
    p.append((C + 0x1C, (rng.choice([0, 1]) << 24) | (rng.choice([0, 1]) << 16)))
    for q in range(4):
        pl = M + q * 0xB400
        s = C + q * 0x18
        p += [(pl + 0xB8A8, rng.choice([0, 1, 1])), (pl + 0xB818, f32(rng.uniform(-200, 50))),
              (s + 0x24, rng.choice([0, 1])), (s + 0x28, rng.choice([1, 1, 2]) << 24), (s + 0x38, rng.choice([0xC7, 3]) << 24),
              (pl + 0xB8B0, rng.randrange(4) << 8)]
        others = [o for o in range(4) if o != q]
        for j, o in enumerate(others):
            p.append((pl + 0xB8B4 + 4 * j, M + o * 0xB400))
        tgt = pts[rng.randrange(4)]
        for j in range(3):
            p.append((pl + 0xB2F4 + 4 * j, f32(tgt[j] + rng.choice([rng.uniform(-3, 3), rng.uniform(-200, 200)]))))
    return p
