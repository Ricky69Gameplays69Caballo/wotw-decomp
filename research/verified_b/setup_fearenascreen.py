"""Arena select screen tests (0x80018234 / 0x800184DC): screen at S+0x100 (team filter flag +0x3F0, timeout counter
+0x3EC near four seconds, preview transition byte), MGR = S+0x8000 (team filter B(+0x2CB), single-arena flag
+0x2D8C8) with the front end at S+0x20000 (0..4 teams of 0..3 members with CPU flags and pads, mode kind 0..2,
previous screen +0x5E0)."""


def setup(rng, S):
    C, M, FE = S + 0x100, S + 0x8000, S + 0x20000
    p = [(0x801A5B44, M), (M + 0x518, FE), (M + 0x2C8, rng.randrange(4)), (M + 0x2D8C8, rng.choice([0, 0, 1])),
         (C + 0x3F0, rng.choice([0, 0, 1])), (C + 0x3EC, rng.choice([0, 100, 239, 240, 241, 199, 200])),
         (C + 0xAC + 0x1B0, rng.choice([0, 0, 1]) << 16), (FE + 0x5E0, rng.randrange(0x20))]
    blob = bytearray(rng.randrange(256) for _ in range(0x60))
    for t in range(4):
        blob[t * 0x17 + 3] = rng.randrange(4)
        for j in range(3):
            blob[t * 0x17 + j] = rng.choice([0, 0, 1])
            blob[t * 0x17 + 0xE + j] = rng.randrange(4)
    blob[0x5C] = rng.randrange(5)
    blob[0x5E] = rng.choice([0, 0, 1, 2])
    p += [(FE + 0x560 + i, int.from_bytes(blob[i:i + 4], "big")) for i in range(0, 0x60, 4)]
    return p
