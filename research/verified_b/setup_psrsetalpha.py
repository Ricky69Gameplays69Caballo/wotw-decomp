"""PSR_SetObjectAlpha tests: geometry at S+0x100 -> header S+0x200 (flags +0x30 with lock / force bits, meshes +0x20
-> S+0x400 or none, count 0..3); each mesh (0x18) has a vertex format (+0x14 top bits: colour or not, low flag byte)
and data (+0 -> S+0x1000 + k * 0x40) with an attribute list (+0xC -> S+0x2000 + k * 0x40, colour type 0xB at a
random entry or absent) and attribute arrays (+8 -> S+0x3000 + k * 0x80: format byte 4 or other, count, colours
-> S+0x6000)."""


def setup(rng, S):
    H = S + 0x200
    p = [(S + 0x100, H), (H + 0x30, rng.choice([0, 0, 0x80, 2, 0x81, 1]) << 24),
         (H + 0x20, rng.choice([S + 0x400, S + 0x400, 0])), (H + 0x24, rng.randrange(4))]
    for k in range(3):
        m = S + 0x400 + k * 0x18
        d, at, ar = S + 0x1000 + k * 0x40, S + 0x2000 + k * 0x40, S + 0x3000 + k * 0x80
        p += [(m, d), (m + 0x14, (rng.choice([0x04, 0x02, 0x06, 0x00, 0x05]) << 24) | (rng.choice([0, 1, 0x80, 0x81]) << 16)),
              (d + 8, ar), (d + 0xC, at)]
        n = rng.randrange(1, 6)
        col = rng.randrange(1, n + 1) if rng.random() < 0.8 else None
        for e in range(1, n + 1):
            p.append((at + e * 8, 0xB if e == col else rng.choice([1, 2, 9, 13])))
        p.append((at + (n + 1) * 8, 0xFF))
        for e in range(n + 2):
            p += [(ar + e * 8, (rng.choice([4, 4, 3, 5]) << 24) | rng.randrange(0, 12)), (ar + e * 8 + 4, S + 0x6000)]
    return p
