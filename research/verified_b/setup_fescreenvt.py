"""Front-end screen tests with a screen vtable: screen at S+0x100 whose vtable (+0x1C -> S+0x900) has its
two-argument slots (+0x38, +0x40, +0x48) on stub 0x80003100 and three-argument slots (+0x50, +0x58) on stub
0x80003104, with small this-adjustments; MGR = S+0x8000 with the front end at S+0x20000."""


def setup(rng, S):
    p = [(0x801A5B44, S + 0x8000), (S + 0x8000 + 0x518, S + 0x20000), (S + 0x11C, S + 0x900)]
    for slot in range(0, 0x80, 8):
        p += [(S + 0x900 + slot, rng.choice([0, 4, 0xFFF8]) << 16),
              (S + 0x904 + slot, 0x80003104 if slot in (0x50, 0x58) else 0x80003100)]
    return p
