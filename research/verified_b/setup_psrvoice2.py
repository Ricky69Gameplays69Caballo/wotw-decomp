"""Stereo voice pair for func_800C6CC0: S+0x100 -> S+0x200 (left / right indices 0..2 at +0 / +4) -> voice table
0x80204E20 + i * 0x98."""


def setup(rng, S):
    p = [(S + 0x100, rng.choice([0, S + 0x200, S + 0x200])), (S + 0x200, rng.randrange(3)), (S + 0x204, rng.randrange(3))]
    for i in range(3):
        p.append((0x80204E20 + i * 0x98, rng.choice([0, S + 0x3000])))
    return p
