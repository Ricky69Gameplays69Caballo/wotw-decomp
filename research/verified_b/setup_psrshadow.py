"""Shadow pass tests: shadows-enabled flag 0x8018896C, the screen descriptor S+0x100 (width +4 / height +6, 0..4)
handed out by the 0x800B65EC stub, the layer descriptor S+0x200 (flags with or without the read-back bit 0x100)
from the 0x800BBCD0 stub, and the shadow buffer pointer 0x801F7D60."""


def setup(rng, S):
    return [(0x8018896C, rng.choice([0, 1, 1])), (S + 0x104, (rng.randrange(5) << 16) | rng.randrange(5)),
            (S + 0x200, rng.choice([0, 0x100, 0x1FF, 0xFEFF]) << 16), (0x801F7D60, S + 0x4000)]
