"""Arena preview tests (0x80012E94 / 0x80012F40): preview object at S+0x100 (state 0..5, fade byte near 0x7E,
frames -1..3, speed / distance around the thresholds, direction 0 / 1), the music-started flag 0x801738BC and the
confirmed flag 0x801A5B24, MGR = S+0x8000 with the front end at S+0x20000 (0..4 teams of 0..3 members, per-member
CPU flag and pad number)."""
import struct


def f32(v):
    return struct.unpack(">I", struct.pack(">f", v))[0]


def setup(rng, S):
    P, M, FE = S + 0x100, S + 0x8000, S + 0x20000
    p = [(0x801A5B44, M), (M + 0x518, FE), (0x801738BC, rng.choice([0, 1])), (0x801A5B24, rng.choice([0, 1])),
         (P + 0x1A8, rng.choice([0, 1, 3, 0xFFFFFFFF])), (P + 0x1AC, rng.choice([2, 7, 0xFFFFFFF0])),
         (P + 0x19C, f32(rng.uniform(0, 40))), (P + 0x1A0, f32(rng.choice([-5.0, 0.0, 3.0, 50.0, 400.0]))),
         (P + 0x1B0, (rng.choice([0, 0x7C, 0x7E, 0x7F, 0xFE, 0xFF]) << 24) | (rng.randrange(6) << 16)
          | (rng.randrange(12) << 8) | rng.choice([0, 1]))]
    for o in (0x148, 0x154, 0x160, 0x16C, 0x178, 0x184, 0x190, 0x194, 0x198):
        p.append((P + o, f32(rng.uniform(-50, 50))))
    blob = bytearray(rng.randrange(256) for _ in range(0x60))
    for t in range(4):
        blob[t * 0x17 + 3] = rng.randrange(4)
        for j in range(3):
            blob[t * 0x17 + j] = rng.choice([0, 1])
            blob[t * 0x17 + 0xE + j] = rng.randrange(4)
    blob[0x5C] = rng.randrange(5)
    p += [(FE + 0x560 + i, int.from_bytes(blob[i:i + 4], "big")) for i in range(0, 0x60, 4)]
    return p
