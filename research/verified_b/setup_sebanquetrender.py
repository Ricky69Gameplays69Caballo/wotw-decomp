"""Banquet render tests (0x800674AC): event at S+0x100 (cloth flag +0x30AC, buffer index +0x3094 0/1, mesh params,
hazard flag +0x30D4, flight segment +0x30DC / +0x30E8, target position +0x30F4 and scale +0x310C, models +4 / +5),
MGR = S+0x8000 with its geometry table (+0x1E8 -> S+0x20000, eight entries whose header S+0x4000 holds the extents
+0 / +0x10 and the scale +0x2C) and the spin counter 0x80183170 near its wrap."""
import struct


def f32(v):
    return struct.unpack(">I", struct.pack(">f", v))[0]


def setup(rng, S):
    C, M = S + 0x100, S + 0x8000
    p = [(0x801A5B44, M), (M + 0x1E8, S + 0x20000), (C + 0x30AC, rng.choice([0, 1])),
         (C + 0x3094, rng.choice([0, 1]) << 24), (C + 0x30D4, rng.choice([0, 1, 1]) << 24),
         (C + 4, (rng.randrange(8) << 24) | (rng.randrange(8) << 16)),
         (C + 0x2064, f32(rng.uniform(-5, 5))), (C + 0x2068, rng.randrange(1 << 32)),
         (C + 0x206C, rng.randrange(1 << 32)), (C + 0x310C, f32(rng.uniform(0.1, 3))),
         (S + 0x4000, f32(rng.uniform(-5, 0))), (S + 0x4010, f32(rng.uniform(1, 5))),
         (S + 0x402C, f32(rng.uniform(0.5, 2))),
         (0x80183170, rng.choice([0, 5, 0x166, 0x167]) << 16)]
    a = [rng.uniform(-50, 50) for _ in range(3)]
    b = list(a) if rng.random() < 0.15 else [rng.uniform(-50, 50) for _ in range(3)]
    for j in range(3):
        p += [(C + 0x30DC + 4 * j, f32(a[j])), (C + 0x30E8 + 4 * j, f32(b[j])),
              (C + 0x30F4 + 4 * j, f32(rng.uniform(-50, 50)))]
    for i in range(8):
        p.append((S + 0x20000 + i * 0x9C, S + 0x4000))
    return p
