"""fstream destructor tests: the object at S+0x100 points at its virtual base S+0x800 (random contents)."""


def setup(rng, S):
    out = [(S + 0x100, S + 0x800)]
    out += [(S + 0x800 + k, rng.getrandbits(32)) for k in range(0, 0x60, 4)]
    return out
