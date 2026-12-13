"""Team screen focus tests (0x800204AC / 0x80020978): the four focused-control pointers of the screen at S+0x100 are
chosen among all its controls (title, slots, panels, pickers, name boxes, back) or an unrelated pointer; positions
are small floats; MGR = S+0x8000."""
import struct


def f32(v):
    return struct.unpack(">I", struct.pack(">f", v))[0]


CONTROLS = [0x20, 0x13C, 0x8AC, 0x119C, 0x1A8C, 0x237C, 0x2E9C, 0x2F2C, 0x2FBC, 0x304C, 0x330C, 0x339C, 0x342C,
            0x34BC, 0x377C, 0x3A38, 0x3CF4, 0x3FB0, 0x426C, 0x49AC, 0x50EC, 0x582C, 0x1000]


def setup(rng, S):
    C = S + 0x100
    p = [(0x801A5B44, S + 0x8000)]
    for i in range(4):
        p.append((C + 4 * i, C + rng.choice(CONTROLS)))
    for c in CONTROLS:
        p += [(C + c + 0x3C, f32(rng.uniform(0, 600))), (C + c + 0x40, f32(rng.uniform(0, 400))),
              (C + c + 0x7C, rng.randrange(0x10000) << 16)]
    return p
