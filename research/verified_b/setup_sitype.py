"""SIDecodeType tests: r3 is built from known device ids (N64 and GameCube families, WaveBird bits) with random
low status bytes or none."""

IDS = [0x00010000, 0x00020000, 0x00040000, 0x02000000, 0x05000000, 0x00030000, 0x00080000, 0x03000000, 0x08000000, 0x09000000, 0x08200000,
       0x08300000, 0x88000000, 0x8B100000, 0x8B000000, 0x8A000000, 0x8C000000, 0xC9000000, 0x89000000, 0x0A000000,
       0x10000000, 0x18000000, 0x0B000000, 0x80000000]


def setup(rng, S):
    return []


def args(rng):
    t = rng.choice(IDS) | (rng.randrange(0x10000) if rng.random() < 0.3 else 0)
    if rng.random() < 0.3:
        t = (t & ~0xFF) | rng.choice([1, 2, 4, 8, 0x10, 0x20, 0x40, 0x80])
    if rng.random() < 0.1:
        t = rng.randrange(1 << 32)
    return t
