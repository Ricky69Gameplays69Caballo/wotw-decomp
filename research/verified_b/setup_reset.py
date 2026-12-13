"""Reset-function queue (0..3 entries with stub callbacks at 0x80003600+) and an active thread list for the OSReset tests."""
Q = 0x802613A0 - 0x7988


def setup(rng, S):
    n = rng.choice([0, 1, 2, 3])
    nodes = [S + 0x2000 + 0x40 * i for i in range(n)]
    p = []
    for i, a in enumerate(nodes):
        p += [(a, 0x80003600 + 4 * i), (a + 4, rng.randrange(4) * 10), (a + 8, nodes[i + 1] if i + 1 < n else 0), (a + 0xC, nodes[i - 1] if i else 0)]
    p += [(Q, nodes[0] if n else 0), (Q + 4, nodes[-1] if n else 0)]
    t = rng.choice([0, 1, 2, 3])
    ths = [S + 0x3000 + 0x400 * i for i in range(t)]
    p += [(0x800000DC, ths[0] if t else 0)]
    for i, a in enumerate(ths):
        p += [(a + 0x2C8, rng.choice([0, 1, 4, 2, 8]) << 16), (a + 0x2FC, ths[i + 1] if i + 1 < t else 0)]
    return p
