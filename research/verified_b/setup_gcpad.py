"""GameCube pad binding tests: pad S+0x1000 with vtable S+0x3000 (slot +0x18 -> stub 0x800B26C4, slot +0x30 -> stub
0x800B269C, random this-adjusts)."""


def setup(rng, S):
    return [(S + 0x1000 + 0xE4, S + 0x3000), (S + 0x3018, rng.choice([0, 4]) << 16), (S + 0x301C, 0x800B26C4),
            (S + 0x3030, rng.choice([0, 0xFFFC]) << 16), (S + 0x3034, 0x800B269C)]
