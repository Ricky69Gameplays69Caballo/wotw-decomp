"""Heap range check tests: heap base SDA(0x7C6C) = S + 0x1000 (range 0x98000); args around both bounds."""
S0 = 0x81600000
LO = S0 + 0x1000
_edges = [LO - 1, LO, LO + 1, LO + 0x98000 - 1, LO + 0x98000, LO + 0x98001, LO + 0x4000, 0, 0xFFFFFFF0]


def setup(rng, S):
    return [(0x802613A0 - 0x7C6C, LO)]


def args(rng):
    return rng.choice(_edges + [0, 1, 0x10, 0x98000, 0x97FFF, rng.randrange(0x100000), 0xFFFFFFFF])
