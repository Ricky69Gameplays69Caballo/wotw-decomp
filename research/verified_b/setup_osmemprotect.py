"""__OSInitMemoryProtection tests: simulated memory size 0x800000F0 and physical size 0x80000028 around the 24 / 48 MB
layouts."""

SIZES = [0x01000000, 0x01800000, 0x01800004, 0x02000000, 0x03000000, 0x03000004, 0x04000000]


def setup(rng, S):
    return [(0x800000F0, rng.choice(SIZES)), (0x80000028, rng.choice(SIZES))]
