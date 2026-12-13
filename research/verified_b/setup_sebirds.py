"""Bird flock tests (0x8007195C): event at S+0x100 with five birds (+0xE78, 0x2C each: position, velocity, timer 1 or
more, state 0..3) and swarm state +0xF54 in 0..4; MGR = S+0x8000 with the camera W(+0x2D878) -> S+0x4000 (eye +0x2EC,
target +0x2F8)."""
import struct


def f32(v):
    return struct.unpack(">I", struct.pack(">f", v))[0]


def setup(rng, S):
    C, M = S + 0x100, S + 0x8000
    p = [(0x801A5B44, M), (M + 0x2D878, S + 0x4000), (C + 0xF54, rng.choice([0, 1, 2, 3, 4, 4]) << 24)]
    for j in range(6):
        p.append((S + 0x4000 + 0x2EC + 4 * j, f32(rng.uniform(-40, 40))))
    for k in range(5):
        q = C + 0xE78 + k * 0x2C
        for j in range(6):
            p.append((q + 4 * j, f32(rng.choice([rng.uniform(-3, 3), rng.uniform(-200, 200)]))))
        p.append((q + 0x28, (rng.choice([1, 1, 2, 5, 0]) << 24) | (rng.randrange(5) << 16)))
    return p
