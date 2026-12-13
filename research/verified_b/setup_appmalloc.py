"""Linear allocator tests: arena base / alt / low / high words (0x800FCC98..0x800FCCA8) with offsets near each other
and near alignment edges; arguments mix powers of two, odd sizes, 0 and sizes that overflow the arena."""
VALS = [0, 1, 2, 4, 8, 0x10, 0x20, 0x40, 0x100, 0x1000, 3, 0x1F, 0x21, 0x123, 0x8000, 0x12E5800, 0xFFFFFFF0]


def setup(rng, S):
    hi = rng.choice([0x12E5800, 0x1000, 0x2000, 0x10020])
    lo = rng.choice([0, 1, 0x1F, 0x20, 0x800, hi - 8, hi, rng.randrange(hi + 1)])
    alt = rng.choice([0, 3, 0x40, hi - 4, rng.randrange(hi + 1)])
    return [(0x800FCC98, rng.choice([0x81000000, 0x80500000])), (0x800FCC9C, alt), (0x800FCCA4, lo), (0x800FCCA8, hi)]


def args(rng):
    return rng.choice(VALS + [rng.randrange(0x3000)])
