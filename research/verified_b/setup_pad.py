"""PAD SI-callback tests: ResettingChan 0..3 / 32, AnalogMode analog-mode field 0..7, Spec 0..5, the SDA channel
bit masks (enabled, resetting, recalibrate, waiting, checking, pending, barrel, x-patch), the Type / Origin /
CmdProbeDevice arrays and the SRAM flags byte 0x800030E3. args(): channel 0..3 and an SI status / type word built
from the interesting device-type bits."""

BITS = [0x80000000, 0x40000000, 0x18000000, 0x08000000, 0x01000000, 0x04000000, 0x00100000, 0x00080000,
        0x00040000]


def mask(rng):
    return rng.choice([0, 0xF0000000, rng.getrandbits(4) << 28, rng.getrandbits(4) << 28, 0x80000000 >> rng.randrange(4)])


def status(rng):
    v = 0x08000000 | 0x01000000 if rng.random() < 0.7 else rng.getrandbits(32) & 0xFF000000
    for b in BITS:
        r = rng.random()
        if r < 0.3:
            v |= b
        elif r < 0.6:
            v &= ~b
    v |= rng.getrandbits(8) & 0xF0
    if rng.random() < 0.3:
        v |= rng.choice([8, 1, 4, 0xF])
    return v & 0xFFFFFFFF


def args(rng):
    return status(rng)


def setup(rng, S):
    out = [(0x802595F4, rng.choice([0, 1, 2, 3, 32, 32, rng.randrange(4)])),
           (0x802595FC, (rng.randrange(8) << 8) | (rng.getrandbits(32) & 0xFFFFF8FF)),
           (0x80259600, rng.randrange(6)),
           (0x802595F8, mask(rng))]
    for a in range(0x80259BDC, 0x80259BF8, 4):
        out.append((a, mask(rng)))
    for off in range(0, 0x50, 4):
        out.append((0x801EF720 + off, rng.getrandbits(32)))
    out.append((0x800030E0, rng.getrandbits(32)))
    return out
