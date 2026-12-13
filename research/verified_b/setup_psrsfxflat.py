"""PSR_SFX_RenderInterfaceFlat tests: texture set at S+0x200 (index table +0x10 -> S+0x300 - 0x7FFF8 so that entry
0xFFFF's image slot +4 lands at S+0x304; image table +0x20 -> S+0x400 whose slots point at image headers
S+0x600 + k * 0x40 with log2 sizes +0x24 / +0x25), colour words at S+0x800."""


def setup(rng, S):
    p = [(S + 0x210, S + 0x300 - 0x7FFF8), (S + 0x220, S + 0x400), (S + 0x304, rng.randrange(4))]
    for k in range(4):
        p += [(S + 0x400 + 0xC * k, S + 0x600 + k * 0x40), (S + 0x624 + k * 0x40, (rng.randrange(11) << 24) | (rng.randrange(11) << 16)),
              (S + 0x800 + 4 * k, rng.choice([0, 0x7E, 0x7F, 0x80, 0xFF, rng.randrange(1 << 32)]))]
    return p


def args(rng):
    return rng.choice([0xFFFF, 0xFFFF, 0, 3, 0x1234])
