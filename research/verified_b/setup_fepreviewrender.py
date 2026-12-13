"""Arena preview render tests (0x800132D8): preview object at S+0x100 whose model tables (+0x74 / +0xA8 / +0xDC /
+0x110, 13 arenas) and backdrop (+0x144) point at model records in S+0x4000 (each with a header pointer whose +0x2C
holds the base scale), corner positions, overlay alpha, transition state / incoming arena; MGR = S+0x8000 with the
fonts object S+0x10000 and the front end S+0x20000 (arena 0..12)."""
import struct


def f32(v):
    return struct.unpack(">I", struct.pack(">f", v))[0]


def setup(rng, S):
    P, M = S + 0x100, S + 0x8000
    p = [(0x801A5B44, M), (M + 0x514, S + 0x10000), (M + 0x518, S + 0x20000),
         (S + 0x20000 + 0x5BC, rng.randrange(13) << 16),
         (P + 0x1B0, (rng.randrange(256) << 24) | (rng.choice([0, 0, 1, 3]) << 16) | (rng.randrange(13) << 8))]
    k = 0
    for table in (0x74, 0xA8, 0xDC, 0x110):
        for a in range(13):
            m = S + 0x4000 + k * 0x60
            p += [(P + table + 4 * a, m), (m, S + 0x3000 + (k % 8) * 0x40)]
            k += 1
    m = S + 0x4000 + k * 0x60
    p += [(P + 0x144, m), (m, S + 0x3000)]
    for h in range(8):
        p.append((S + 0x3000 + h * 0x40 + 0x2C, f32(rng.uniform(0.5, 2))))
    for o in range(0x148, 0x18C, 4):
        p.append((P + o, f32(rng.uniform(-100, 100))))
    return p
