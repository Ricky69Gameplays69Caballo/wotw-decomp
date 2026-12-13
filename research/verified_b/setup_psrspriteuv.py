"""Sprite submit tests: sprite at S+0x100 (texture set +0 -> S+0x200 or none, image index 0..3 or 0xFFFF, texel
rect), texture set (index table +0x10 -> S+0x300: image slot +4 per 8-byte entry; image table +0x20 -> S+0x400 or
none, 0xC per slot whose first word points at an image header S+0x600 + k * 0x40 with log2 sizes +0x24 / +0x25),
colour words at S+0x800 (low bytes 0..255)."""


def setup(rng, S):
    p = [(S + 0x100, rng.choice([S + 0x200, S + 0x200, 0])),
         (S + 0x104, (rng.choice([0, 1, 2, 3, 0xFFFF]) << 16) | rng.randrange(1 << 16)),
         (S + 0x108, rng.randrange(1 << 32)), (S + 0x10C, rng.randrange(1 << 16) << 16),
         (S + 0x210, S + 0x300), (S + 0x220, rng.choice([S + 0x400, S + 0x400, 0]))]
    for k in range(4):
        p += [(S + 0x304 + 8 * k, rng.randrange(4)), (S + 0x400 + 0xC * k, S + 0x600 + k * 0x40),
              (S + 0x624 + k * 0x40, (rng.randrange(11) << 24) | (rng.randrange(11) << 16))]
        p.append((S + 0x800 + 4 * k, rng.choice([0, 0x7E, 0x7F, 0x80, 0xFF, rng.randrange(1 << 32)])))
    return p
