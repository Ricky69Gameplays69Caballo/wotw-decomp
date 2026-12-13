"""Boxing event tests (0x800697F4 / 0x80069B44): an object at S+0x2000 (player 1..4, radius 2..12, position in the
ring 0..140 x 0..140 near the ropes at 15 / 123, height around 50) moved by an offset of +-4 at S+0x2100; animation
list (count +8 = 0..3, records at S+0x3000 with start / end frames around the counters +0x18 and active flags +0x28)
for the event at S+0x100; MGR = S+0x8000."""
import struct


def f32(v):
    return struct.unpack(">I", struct.pack(">f", v))[0]


def setup(rng, S):
    C, O = S + 0x100, S + 0x2000
    p = [(0x801A5B44, S + 0x8000), (O, rng.randrange(1, 5) << 24), (O + 4, f32(rng.uniform(2, 12))),
         (O + 8, f32(rng.choice([rng.uniform(0, 30), rng.uniform(110, 140), rng.uniform(30, 110)]))),
         (O + 0xC, f32(rng.uniform(20, 70))),
         (O + 0x10, f32(rng.choice([rng.uniform(0, 30), rng.uniform(110, 140), rng.uniform(30, 110)]))),
         (C + 8, rng.randrange(4)), (C + 0x14, S + 0x3000)]
    for i in range(3):
        p.append((S + 0x2100 + 4 * i, f32(rng.uniform(-4, 4))))
    for k in range(4):
        f = rng.randrange(6)
        p += [(C + 0x18 + 4 * k, f), (C + 0x28 + 4 * k, rng.choice([0, 1])),
              (S + 0x3000 + 0x20 * k + 4, rng.choice([f, f - 1, 0])), (S + 0x3000 + 0x20 * k + 8, rng.choice([f + 1, f + 5]))]
    return p
