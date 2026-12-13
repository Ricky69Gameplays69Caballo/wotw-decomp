"""PSR set-colour tests: geometry at S+0x100 -> header S+0x200 (meshes +0x20 -> S+0x400, count 0..3); each mesh's
data (+0 -> S+0x1000 + k * 0x40) has an attribute list (+0xC -> S+0x2000 + k * 0x40, colour type 0xB at a random
entry or absent) and attribute arrays (+8 -> S+0x3000 + k * 0x80: format byte 1 / 2 / 3 / 4 / 5, count 0..11,
colours -> S+0x6000 + k * 0x100)."""


def setup(rng, S):
    H = S + 0x200
    p = [(S + 0x100, H), (H + 0x20, S + 0x400), (H + 0x24, rng.randrange(4))]
    for k in range(3):
        m = S + 0x400 + k * 0x18
        d, at, ar = S + 0x1000 + k * 0x40, S + 0x2000 + k * 0x40, S + 0x3000 + k * 0x80
        p += [(m, d), (d + 8, ar), (d + 0xC, at)]
        n = rng.randrange(1, 6)
        col = rng.randrange(1, n + 1) if rng.random() < 0.8 else None
        for e in range(1, n + 1):
            p.append((at + e * 8, 0xB if e == col else rng.choice([1, 2, 9, 13])))
        p.append((at + (n + 1) * 8, 0xFF))
        for e in range(n + 2):
            p += [(ar + e * 8, (rng.choice([1, 2, 3, 4, 5]) << 24) | rng.randrange(0, 12)), (ar + e * 8 + 4, S + 0x6000 + k * 0x100)]
    return p
