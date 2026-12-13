"""func_80007ABC tests: ctx = S+0x100 with channel 0 / 1 at +4 and random slot records; the state word 0x800FC1C8 is
0..3 (3 = no state, falls straight to the result handling)."""


def setup(rng, S):
    p = [(0x800FC1C8, rng.choice([0, 0, 1, 1, 2, 2, 3])), (S + 0x104, rng.choice([0, 1]))]
    for o in range(0x48, 0x80, 4):
        p.append((S + 0x100 + o, rng.getrandbits(32)))
    return p
