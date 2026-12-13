"""__int_to_char tests: a buffer ending at S+0x240; args(rng): format flags mixing basefield (0x10 / 0x20 / 0x38 / 0),
showbase 0x200, showpos 0x800, uppercase 0x4000 and noise."""


def args(rng):
    f = rng.choice([0, 0x10, 0x20, 0x08, 0x30, 0x38])
    for bit in (0x200, 0x800, 0x4000):
        if rng.random() < 0.5:
            f |= bit
    return f | (rng.getrandbits(16) & ~0x4A38 if rng.random() < 0.3 else 0)


def setup(rng, S):
    return []
