"""Banquet hazard tests (0x80065E84 / 0x80066258): event at S+0x100 (table active flag, hazard state 0..4, throw
timer 0..170, segment ends and sphere centre near the object, sphere radius), object at S+0x2000 (player 1..4,
radius, position), output vector at S+0x2100; MGR = S+0x8000 with the camera object at S+0x9000."""
import struct


def f32(v):
    return struct.unpack(">I", struct.pack(">f", v))[0]


def setup(rng, S):
    C, O, M = S + 0x100, S + 0x2000, S + 0x8000
    pos = [rng.uniform(-60, 60) for _ in range(3)]
    p = [(0x801A5B44, M), (M + 0x2D878, S + 0x9000), (S + 0x92F8, f32(rng.uniform(-50, 50))),
         (S + 0x9300, f32(rng.uniform(-50, 50))), (C + 0x30B0, rng.choice([0, 1])),
         (C + 0x30D4, rng.choice([0, 1, 2, 3, 3, 4]) << 24), (C + 0x30D8, rng.choice([0, 2, 3, 4, 50, 75, 76, 99, 100, 120, 159, 160, 170])),
         (C + 0x3110, f32(rng.uniform(1, 20))), (O, rng.randrange(1, 5) << 24), (O + 4, f32(rng.uniform(1, 15)))]
    for i in range(3):
        p.append((O + 8 + 4 * i, f32(pos[i])))
        p.append((C + 0x30F4 + 4 * i, f32(pos[i] + rng.uniform(-30, 30))))
        p.append((C + 0x30DC + 4 * i, f32(pos[i] + rng.uniform(-40, 40))))
        p.append((C + 0x30E8 + 4 * i, f32(pos[i] + rng.uniform(-40, 40))))
    return p
