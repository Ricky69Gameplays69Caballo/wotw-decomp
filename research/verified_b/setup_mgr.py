"""Generic: MGR (0x801A5B44) = S+0x8000 (scratch contents stay random)."""


def setup(rng, S):
    return [(0x801A5B44, S + 0x8000)]
