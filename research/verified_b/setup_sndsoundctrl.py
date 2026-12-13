"""Sound control tests: sound-up flag 0x80259730; the slot stub returns 0..1 or -1; instances 0x8020741C (voice +0
0..3, second voice +4 -1 or 0..3, z +0x1C, active +0x5C); voice allocation table 0x80208D1C; the stream record
0x8020921C (owner +0 pointing at an instance or not, busy +4)."""
import struct


def f32(v):
    return struct.unpack(">I", struct.pack(">f", v))[0]


def setup(rng, S):
    p = [(0x80259730, rng.choice([0, 1, 1, 1])), (0x8020921C, rng.choice([0x8020741C, 0x80207480, 0])),
         (0x80209220, rng.choice([0, 1, 1]))]
    for k in range(2):
        e = 0x8020741C + k * 0x64
        p += [(e, rng.randrange(4)), (e + 4, rng.choice([0xFFFFFFFF, rng.randrange(4)])), (e + 0x1C, f32(rng.uniform(-50, 50))),
              (e + 0x5C, rng.choice([0, 1, 1]))]
    for v in range(4):
        p.append((0x80208D1C + 4 * v, rng.choice([0, 1, 1])))
    return p
