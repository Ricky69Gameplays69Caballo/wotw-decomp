"""Settings validation tests (0x80029C74): a settings block at 0x801A5B48 that is valid most of the time with one or
two fields broken (flag words 2 / 0xFFFFFFFF, volumes out of range or NaN, bad round time / rounds / last byte)."""
import struct


def f32(v):
    return struct.unpack(">I", struct.pack(">f", v))[0]


def setup(rng, S):
    G = 0x801A5B48
    words = {o: rng.choice([0, 1]) for o in list(range(0x44, 0x70, 4)) + list(range(0x70, 0xA4, 4)) + list(range(0xA4, 0xBC, 4))}
    vol = {0xC0: f32(rng.choice([0.0, 0.5, 1.0])), 0xC4: f32(rng.choice([0.0, 0.7, 1.0]))}
    time_ = rng.choice([0x3C, 0x5A, 0x78, 0xFFFFFFFF])
    rounds, last = rng.choice([1, 3, 5]), rng.randrange(6)
    for _ in range(rng.choice([0, 0, 1, 2])):
        kind = rng.randrange(5)
        if kind == 0:
            words[rng.choice(list(words))] = rng.choice([2, 0xFFFFFFFF])
        elif kind == 1:
            vol[rng.choice([0xC0, 0xC4])] = rng.choice([f32(-0.5), f32(1.5), 0x7FC00000])
        elif kind == 2:
            time_ = rng.choice([0, 30, 0x5B])
        elif kind == 3:
            rounds = rng.choice([0, 2, 4, 6])
        else:
            last = rng.choice([6, 0xFF])
    p = [(G + o, v) for o, v in words.items()] + [(G + o, v) for o, v in vol.items()]
    p += [(G + 0xC8, time_), (G + 0xCC, rounds << 24), (G + 0xBC, last << 24)]
    return p
