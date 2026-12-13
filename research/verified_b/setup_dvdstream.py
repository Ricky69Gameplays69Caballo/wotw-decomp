"""DVDPrepareStreamAsync tests: file info S+0x800 (start +0x30, length +0x34) with 32 KB-aligned and unaligned
starts / lengths; args draws stream lengths and offsets that are 0, 32 KB multiples, unaligned, or past the end."""


def args(rng):
    return rng.choice([0, 0x8000, 0x10000, 0x18000, 0x4000, 0x20000, 0x8001])


def setup(rng, S):
    return [(S + 0x830, rng.choice([0, 0x8000, 0x18000, 0x12345])), (S + 0x834, rng.choice([0x20000, 0x18000, 0x10000, 0x8100])),
            (S + 0x838, rng.choice([0, 0x800AE250]))]
