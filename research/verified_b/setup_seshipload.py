"""Ship load tests (0x80073FEC): event at S+0x100 and MGR = S+0x10000; everything the routine writes starts zeroed."""


def setup(rng, S):
    return [(0x801A5B44, S + 0x10000)]
