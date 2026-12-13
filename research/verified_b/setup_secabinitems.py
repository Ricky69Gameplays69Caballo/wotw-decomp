"""Event item tests (0x8006CF6C / 0x8006D044): event at S+0x100 (effect bytes, sound flag, two items with state 0..2,
per-player block bytes and positions near the object at S+0x2000 (player 1..4, radius, position)); MGR = S+0x8000."""
import struct


def f32(v):
    return struct.unpack(">I", struct.pack(">f", v))[0]


def setup(rng, S):
    C, O = S + 0x100, S + 0x2000
    pos = [rng.uniform(-50, 50) for _ in range(3)]
    p = [(0x801A5B44, S + 0x8000), (C + 0xC0, (rng.choice([0xC7, 2]) << 24) | (rng.choice([0xC7, 4]) << 16)),
         (C + 0xD8, rng.choice([0, 1])), (O, rng.randrange(1, 5) << 24), (O + 4, f32(rng.uniform(1, 15)))]
    for i in range(3):
        p.append((O + 8 + 4 * i, f32(pos[i])))
    for k in range(2):
        it = C + 0xEC + k * 0xB68
        p.append((it + 0xB5C, (rng.choice([0, 1, 1, 2]) << 24) | (rng.choice([0, 0, 5]) << 16) | (rng.choice([0, 0, 5]) << 8) | rng.choice([0, 5])))
        p.append((it + 0xB60, rng.choice([0, 0, 5]) << 24))
        for i, o in enumerate((0xB3C, 0xB40, 0xB44)):
            p.append((it + o, f32(pos[i] + rng.uniform(-25, 25))))
    return p
