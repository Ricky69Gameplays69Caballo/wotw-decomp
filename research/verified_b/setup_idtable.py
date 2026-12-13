"""id <-> value table tests (0x80208E1C, 64 pairs): random pairs with repeats; args draw a present id / value or a miss."""
TABLE = 0x80208E1C
_vals = []


def setup(rng, S):
    global _vals
    _vals = [rng.choice([rng.randrange(8), rng.randrange(1 << 32)]) for _ in range(128)]
    return [(TABLE + 4 * i, v) for i, v in enumerate(_vals)]


def args(rng):
    return rng.choice(_vals + [rng.randrange(8), 0xFFFFFFFF])
