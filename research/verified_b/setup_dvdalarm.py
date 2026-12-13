"""DVDTestAlarm: args is the DVD reset alarm 0x801EF450, one of the dvdlow alarms, a neighbour or a random address."""


def args(rng):
    return rng.choice([0x801EF450, 0x801EF598, 0x801EF570, 0x801EF454, rng.getrandbits(32)])


def setup(rng, S):
    return []
