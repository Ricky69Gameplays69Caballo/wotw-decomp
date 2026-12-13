"""APP_Process tests. Requested / current mode 0..9, front-end object FE = S+0x40000 (substate 0..14, 0..4 teams of
0..3 members, at most 4 players, arena 0..12, mode kind 0..6), MGR = S+0x1000 with pause word, game flags, an
optional arena object (vtable: two-argument release slot +8/+0xC = stub 0x80003104, other slots = stub 0x80003100)
and the loading-screen object (vtable pointer at +8)."""


def setup(rng, S):
    M, FE = S + 0x1000, S + 0x40000
    req = rng.choice([0, 1, 2, 2, 3, 4, 5, 5, 5, 6, 7, 7, 8, 9])
    cur = req if rng.random() < 0.8 else rng.randrange(10)
    p = [(0x80194BB8, (req << 24) | (cur << 16) | rng.randrange(0x10000)),
         (0x80194BBC, rng.getrandbits(32)), (0x800FCC90, rng.choice([0, 1])),
         (0x801A5B44, M), (M + 0x518, FE), (M + 0x500, rng.choice([0, 0, 0x100, 0x80000000])),
         (M + 0x2D898, S + 0x6000), (S + 0x6008, S + 0x6100), (S + 0x6118, rng.choice([0, 8]) << 16),
         (S + 0x611C, 0x80003100)]
    for off in (0x2D8A4, 0x2D8A8, 0x2D8AC, 0x2D8B0, 0x2D8C0):
        p.append((M + off, rng.choice([0, 0, 1])))
    if rng.random() < 0.7:
        p += [(M + 0x2D880, S + 0x5000), (S + 0x5000, S + 0x5100)]
        for slot in (8, 0x10, 0x18, 0x20, 0x28):
            p += [(S + 0x5100 + slot, rng.choice([0, 4, 0xFFFC]) << 16),
                  (S + 0x5100 + slot + 4, 0x80003104 if slot == 8 else 0x80003100)]
    else:
        p.append((M + 0x2D880, 0))
    p.append((M + 0x2D874, (rng.randrange(0, 5) << 24) | (rng.randrange(0, 5) << 16)))
    teams = rng.randrange(0, 5)
    sizes, left = [], 4
    for t in range(4):
        n = rng.randrange(0, min(3, left) + 1) if t < teams else rng.randrange(0, 4)
        if t < teams:
            left -= n
        sizes.append(n)
    sub = rng.randrange(0, 15)
    p += [(FE + 0x430, (rng.randrange(256) << 8) | sub), (FE + 0x434, rng.getrandbits(32))]
    blob = bytearray(rng.randrange(256) for _ in range(0x70))
    for t in range(4):
        base = t * 0x17
        blob[base + 3] = sizes[t]
        for j in range(0x14):
            blob[base + 4 + j] = rng.randrange(0, 6)
    blob[0x5C] = teams
    blob[0x5D] = rng.randrange(0, 13)
    blob[0x5E] = rng.randrange(0, 7)
    blob[0x5F] = rng.randrange(0, 4)
    p += [(FE + 0x560 + i, int.from_bytes(blob[i:i + 4], "big")) for i in range(0, 0x60, 4)]
    p.append((FE + 0x5CC, rng.choice([0, 1])))
    return p
