"""Effect removal tests: effect state 0x801F7D64 (data bank +8 -> S+0x8000 or none with size +0xC, records +0x10 ->
S+0x1000 with count +0x28 1..4, pools +0x38 -> S+0x3000); each record has a block pointer (+0, often null) inside a
pool's area and a pool index (+0xDC, -1 or 0..1); pools have block size +0xC, free count +0x14, flags +0x18 ->
S+0x3800 + k * 0x40 and base +0x1C -> S+0x4000 + k * 0x400."""


def setup(rng, S):
    p = [(0x801F7D6C, rng.choice([S + 0x8000, 0])), (0x801F7D70, rng.choice([4, 8, 0x10]) << 16),
         (0x801F7D74, S + 0x1000), (0x801F7D8C, rng.randrange(1, 5)), (0x801F7D9C, S + 0x3000)]
    for k in range(2):
        pl = S + 0x3000 + k * 32
        p += [(pl + 0xC, rng.choice([0x20, 0x40])), (pl + 0x14, rng.randrange(8)), (pl + 0x18, S + 0x3800 + k * 0x40),
              (pl + 0x1C, S + 0x4000 + k * 0x400)]
    for r in range(4):
        e = S + 0x1000 + r * 0xE8
        pool = rng.choice([0xFFFFFFFF, 0, 1])
        blk = 0 if rng.random() < 0.2 else S + 0x4000 + (pool & 1) * 0x400 + 0x40 * rng.randrange(8)
        p += [(e, blk), (e + 0xDC, pool)] + [(e + k, rng.randrange(1 << 32)) for k in range(4, 0xDC, 0x18)]
    for k in range(0, 0x40, 4):
        p.append((S + 0x8000 + k, rng.randrange(1 << 32)))
    return p
