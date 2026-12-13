"""Bank sample data tests: sound-up flag 0x80259730, sample byte counter 0x8025BDA8, free list count 0x80259788
(0..3); a bank header at S+0x100 (loaded flag +0, table offset +4, sample size +0x24 or 0, ARAM block +0x2C..+0x34),
a name with a dot extension at S+0x300, and the bank table 0x80204A60 whose slots may hold the header."""


def setup(rng, S):
    name = rng.choice([b"SFX\\BANK01.POL", b"A.B.SND", b"x.y", b".gc"])
    name = name + b"\0" + bytes(-(len(name) + 1) % 4)
    p = [(0x80259730, rng.choice([0, 1, 1, 1])), (0x8025BDA8, rng.randrange(1 << 20)), (0x80259788, rng.randrange(4)),
         (S + 0x100, rng.choice([0, 1, 1])), (S + 0x104, rng.randrange(0x1000)), (S + 0x124, rng.choice([0, 0x2000, 0x10])),
         (S + 0x12C, rng.randrange(1 << 24)), (S + 0x130, rng.randrange(1 << 24)), (S + 0x134, rng.randrange(1 << 24))]
    p += [(S + 0x300 + k, int.from_bytes(name[k:k + 4], "big")) for k in range(0, len(name), 4)]
    slot = rng.randrange(40)
    for i in range(32):
        p += [(0x80204A60 + 8 * i, S + 0x100 if i == slot else S + 0x900 + i * 0x10), (0x80204A64 + 8 * i, i)]
    return p


def args(rng):
    return rng.choice([0x81600100, 0x81600100, 0])

