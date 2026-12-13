"""__DVDLowTestAlarm: args is one of the two dvdlow alarms (0x801EF598, 0x801EF570), a neighbour, or a random address."""


def args(rng):
    return rng.choice([0x801EF598, 0x801EF570, 0x801EF548, 0x801EF59C, rng.getrandbits(32)])


def setup(rng, S):
    return []
