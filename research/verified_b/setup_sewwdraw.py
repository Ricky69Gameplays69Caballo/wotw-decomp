"""SE_WildWest render tests: self = S+0x100 (state 0..3, timer, path progress around 0.9 / the fade thresholds, cloud and
debris angles 0..359, stretch factors, debris records, windmill angle, geometry ids 0..5); the geometry table (MGR+0x1E8 ->
S+0x30000) points each record at a model header with a scale; camera object at S+0x3400 with eye / target / up."""
import struct


def setup(rng, S):
    f = lambda v: struct.unpack(">I", struct.pack(">f", v))[0]
    self, M = S + 0x100, S + 0x10000
    p = [(0x801A5B44, M), (M + 0x2D878, S + 0x3400), (M + 0x2D87C, S + 0x40000), (M + 0x1E8, S + 0x30000)]
    for g in range(6):
        p.append((S + 0x30000 + g * 0x9C, S + 0x2F000 + g * 0x40))
        p.append((S + 0x2F000 + g * 0x40 + 0x2C, f(rng.uniform(0.3, 3))))
    for o in range(0x2EC, 0x310, 4):
        p.append((S + 0x3400 + o, f(rng.uniform(-100, 100))))
    p.append((self + 0xC4, rng.choice([0, 1, 2, 2, 3]) << 24))
    p.append((self + 0x80, rng.choice([0, 1, 50, 0xB3, rng.getrandbits(16)])))
    p.append((self + 0xC38, f(rng.choice([0.05, 0.5, 0.95, 1.5, rng.uniform(0, 1.2)]))))
    p.append((self + 0xC3C, rng.randrange(360)))
    p.append((self + 0xC40, rng.randrange(360)))
    for k in range(3):
        p.append((self + 0xC48 + 4 * k, f(rng.uniform(0.5, 2))))
    for o in (0xC08, 0xC0C, 0xC10, 0xC20, 0xC28):
        p.append((self + o, f(rng.uniform(-50, 50))))
    p.append((self + 0x40, (rng.randrange(6) << 24) | (rng.randrange(6) << 16) | (rng.randrange(6) << 8) | rng.randrange(6)))
    p.append((self + 0x44, (rng.randrange(6) << 24) | (rng.randrange(6) << 16) | (rng.randrange(6) << 8) | rng.randrange(6)))
    p.append((self + 0x48, rng.randrange(6) << 24 | rng.randrange(360) << 0))
    p.append((self + 0x4A - 2, rng.randrange(360)))
    for k in range(5):
        r = self + k * 0x14
        p.append((r + 0xC5C, f(rng.uniform(-5, 40))))
        p.append((r + 0xC60, f(rng.uniform(0, 30))))
        p.append((r + 0xC64, (rng.randrange(360) << 16) | rng.randrange(360)))
        p.append((r + 0xC68, (rng.randrange(360) << 16) | rng.randrange(360)))
        p.append((r + 0xC6C, (rng.randrange(20) << 16) | (rng.randrange(6) << 8)))
    return p
