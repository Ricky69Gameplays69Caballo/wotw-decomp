"""VIConfigure tests: a render mode at S+0x100 (tv mode = format * 4 + scan mode with formats 0/1/2/4/5/6 and scan
modes 0..3, plus the special modes 2 / 3 / 0x1A; fb width 640 / 320 / 704, xfb height 480 / 528, origins and sizes,
xfb mode 0 / 1), boot TV format 0x800000CC 0..6, the shadow record 0x801EF5D8 random, SRAM display offsets
0x80259B9C / 0x80259B9E, the debug-message flag, the VI-initialised flag 0x80259B98 and the frame-buffer-set flag
0x80259BD0."""
import struct


def setup(rng, S):
    rm = S + 0x100
    fmt = rng.choice([0, 0, 1, 2, 4, 5, 6, 3])
    mode = rng.choice([fmt * 4 + rng.randrange(4), 2, 3, 0x1A])
    body = struct.pack(">IHHHHHHHH", mode, rng.choice([640, 320, 704, 608]), rng.choice([480, 528]),
                       rng.choice([480, 528, 240]), rng.choice([40, 0, 32, 80]), rng.choice([0, 24, 1, 47]),
                       rng.choice([640, 670, 704, 320]), rng.choice([480, 448, 574]), 0)
    body += struct.pack(">I", rng.choice([0, 1]))
    out = [(rm + k, int.from_bytes(body[k:k + 4], "big")) for k in range(0, len(body), 4)]
    out += [(0x800000CC, rng.choice([0, 1, 2, 5, 6, 3, rng.randrange(7)])),
            (0x80259B9C, ((rng.randrange(-30, 31) & 0xFFFF) << 16) | (rng.randrange(-30, 31) & 0xFFFF)),
            (0x80259BD4, rng.choice([0, 1])), (0x80259B98, rng.choice([1, 1, 0])), (0x80259BD0, rng.choice([0, 1])),
            (0x80259BA8, rng.getrandbits(32)), (0x80259BAC, rng.getrandbits(32))]
    for off in range(0, 0x148, 4):
        out.append((0x801EF5D8 + off, rng.getrandbits(32)))
    out.append((0x801EF5D8 + 0x114, rng.randrange(4)))
    return out
