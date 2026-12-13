"""Small special-event handler tests: cabin state byte +0x1C14 = 0..4 and an animation list (count +8 = 0..4,
records at S+0x3000) for the object at S+0x100."""


def setup(rng, S):
    C = S + 0x100
    return [(C + 0x1C14, rng.randrange(5) << 24), (C + 8, rng.randrange(5)), (C + 0x14, S + 0x3000)]
