"""VI part 3 tests: a horizontal/vertical record at S+0x100 (x offset byte +0x2C, stride +0xE, pan x +0x16, pan y
+0xA odd / even, field mode +0x20, buffer addresses +0x30 / +0x48 below or above 16 MB, 3D flag +0x44, threeD byte
+0x3C), output words S+0x200.., the shadow block 0x801EF5D8 (+0x6C non-interlace bit) and the changed mask, the
retrace count 0x80259B7C = 5 (the sleep stub advances it), and args for setVerticalRegs (positions, sizes, blanking)."""


def args(rng):
    return rng.choice([0, 1, 2, 3, 0x10, 0x11, 0x1E0, 0x1DF, 0x20D, 0xF0, rng.getrandbits(16), rng.getrandbits(32)])


def setup(rng, S):
    hv = S + 0x100
    return [(hv + 0x2C, rng.randrange(256) << 24), (hv + 0xC, rng.getrandbits(16)), (hv + 0x14, rng.getrandbits(32)),
            (hv + 0x8, rng.getrandbits(32)), (hv + 0x20, rng.choice([0, 1])),
            (hv + 0x30, rng.choice([0x80300000, 0x81200000, 0x0000F000, 0xC1000000])),
            (hv + 0x48, rng.choice([0x80300000, 0x81200000])), (hv + 0x44, rng.choice([0, 1])),
            (hv + 0x3C, rng.randrange(256) << 24), (S + 0x208, rng.choice([0, 0x2000000])),
            (S + 0x20C, rng.choice([0, 0x2000000])), (0x801EF5D8 + 0x6C, rng.getrandbits(32)),
            (0x80259BA8, rng.getrandbits(32)), (0x80259BAC, rng.getrandbits(32)), (0x80259B7C, 5)]
