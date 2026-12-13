"""Cabin render tests (0x8006BB94): event at S+0x100 (flood state +0x1C14 0..3, waterline +0x1C08, model bytes
+0x1D9..+0x1E1, crate and plank records with model bytes +0x1C / +0x160, per-player bubble cycle +0xA74 around 99 /
119, helmet and bubble geometry headers, head lift +0xA64, orientation +0xA78, ring flags +0xCD8 with headers);
MGR = S+0x8000 (geometry table +0x1E8 -> S+0x20000 with header S+0x4000, sound block W(+0x2D888) -> S+0x3100 with
the per-player flags +0x88, player count, players with active flag, diving bits +0xB900 and head W(+0x17BC))."""
import struct


def f32(v):
    return struct.unpack(">I", struct.pack(">f", v))[0]


def setup(rng, S):
    C, M = S + 0x100, S + 0x8000
    m = lambda: rng.randrange(8)
    p = [(0x801A5B44, M), (M + 0x1E8, S + 0x20000), (M + 0x2D888, S + 0x3100), (M + 0x2D874, rng.randrange(5) << 24),
         (S + 0x402C, f32(rng.uniform(0.5, 2))), (S + 0x4100 + 0x2C, f32(rng.uniform(0.5, 2))),
         (C + 0x1C14, rng.choice([0, 2, 2, 3]) << 24), (C + 0x1D8, (m() << 16) | (m() << 8) | m()),
         (C + 0x1DC, (m() << 24) | (m() << 16) | (m() << 8) | m()), (C + 0x1E0, (m() << 24) | (m() << 16)),
         (C + 0xA74, int.from_bytes(bytes(rng.choice([0, 98, 99, 100, 118, 119]) for _ in range(4)), "big"))]
    for i in range(8):
        p.append((S + 0x20000 + i * 0x9C, S + 0x4000))
    for j in range(3):
        p.append((C + 0x1C08 + 4 * j, f32(rng.uniform(-50, 50))))
    for k in range(9):
        e = C + k * 0x24
        p.append((e + 0x1C, m() << 24))
        for j in range(3):
            p += [(e + 4 + 4 * j, f32(rng.uniform(-9, 9))), (e + 0x10 + 4 * j, f32(rng.uniform(-1, 1)))]
    for k in range(4):
        e = C + k * 0x24
        p.append((e + 0x160, m() << 24))
        for j in range(3):
            p.append((e + 0x148 + 4 * j, f32(rng.uniform(-9, 9))))
    for q in range(4):
        pl = M + q * 0xB400
        p += [(pl + 0xB8A8, rng.choice([0, 1, 1])), (pl + 0xB900, rng.choice([0, 0x10000, 0x10000, 0xFFFEFFFF])),
              (pl + 0x17BC, S + 0x5000 + q * 0x40), (S + 0x3188 + 4 * q, rng.choice([0, 1, 1])),
              (C + 0x314 + q * 0x9C, S + 0x4100), (C + 0x584 + q * 0x9C, S + 0x4000), (C + 0x7F4 + q * 0x9C, S + 0x4100),
              (C + 0xA64 + 4 * q, f32(rng.uniform(0, 5)))]
        for j in range(3):
            p.append((S + 0x5030 + q * 0x40 + 4 * j, f32(rng.uniform(-50, 50))))
        for j in range(11):
            p.append((C + 0xA78 + q * 0x40 + 4 * j, f32(rng.uniform(-1, 1))))
        for k in range(5):
            o = C + k * 0xCC + q * 0x3FC
            p += [(o + 0xCD8, rng.choice([0, 1])), (o + 0xC3C, S + 0x4000)]
            for j in range(3):
                p += [(o + 0xC18 + 4 * j, f32(rng.uniform(-50, 50))), (o + 0xC30 + 4 * j, f32(rng.uniform(-1, 1)))]
    return p
