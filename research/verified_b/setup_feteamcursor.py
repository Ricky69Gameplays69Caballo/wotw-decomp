"""Team screen cursor tests (0x8001FE7C / 0x80020130 / 0x80020234): screen at S+0x100 with cursors (columns 0..3,
rows 0..5) for the four pads and its vtable (+0x1C -> S+0x900, slot +0x50 = stub 0x80003104); MGR = S+0x8000."""


def setup(rng, S):
    C, M = S + 0x100, S + 0x8000
    p = [(0x801A5B44, M), (C + 0x1C, S + 0x900), (S + 0x950, rng.choice([0, 4]) << 16), (S + 0x954, 0x80003104)]
    for i in range(4):
        p += [(C + 0x641C + 4 * i, rng.randrange(4)), (C + 0x642C + 4 * i, rng.randrange(6))]
    return p
