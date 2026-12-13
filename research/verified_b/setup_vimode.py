"""__VIInit tests: args = valid TV modes only (an invalid mode makes the original read a null timing record), with
random VI registers and boot low memory 0x800000CC."""


def args(rng):
    return rng.choice([0, 1, 2, 3, 4, 5, 8, 9, 16, 17, 20, 21, 24, 26])


def setup(rng, S):
    return [(0xCC002000 + off, rng.getrandbits(32)) for off in range(0, 0x80, 4)] + [(0x800000CC, rng.getrandbits(32))]
