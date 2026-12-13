"""Scene geometry tests: MGR = S+0x8000 with the geometry table W(+0x1E8) at S+0x20000 (random contents)."""


def setup(rng, S):
    return [(0x801A5B44, S + 0x8000), (S + 0x81E8, S + 0x20000)]
