"""_S_chunk_alloc tests: pool pointers (start / end / heap size in the small-data area) inside scratch with
0..0x300 bytes left, nobjs at S+0x100, and the 16 free lists (0x80188344) mostly empty, some holding a block of
scratch whose link word is random."""


def setup(rng, S):
    start = S + 0x2000 + 8 * rng.randrange(0x40)
    left = rng.choice([0, 8, 16, 24, 0x20, 0x40, 0x100, 0x300, 8 * rng.randrange(0x60)])
    p = [(0x802613A0 - 0x7CC8, start), (0x802613A0 - 0x7CC4, start + left),
         (0x802613A0 - 0x7CC0, rng.choice([0, 0x100, 0x1000, 0x12345])), (S + 0x100, rng.choice([1, 2, 5, 20]))]
    for i in range(16):
        q = S + 0x6000 + i * 0x100 if rng.random() < 0.3 else 0
        p.append((0x80188344 + 4 * i, q))
        if q:
            p.append((q, rng.choice([0, S + 0x7000])))
    return p
