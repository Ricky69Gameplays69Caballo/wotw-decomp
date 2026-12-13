"""GX FIFO / PE tests: __GXData (SDA 0x8025AAA8) points at a random 0x600-byte record at S+0x1000 (dirty-state word
+0x5AC 0/1, abort-wait byte +0x5AA); register pointers __cpReg 0xCC000000, __peReg 0xCC001000, __piReg 0xCC003000 and
__memReg -> a stable RAM copy at S+0x400; FIFO objects at S+0x100 / S+0x140; CPUFifo / GPFifo chosen from those (so
they are sometimes equal); thread, overflow, linked byte and the callback pointers (0 or the stubbed 0x80091AEC)."""


def setup(rng, S):
    gx = S + 0x1000
    out = [(0x8025AAA8, gx), (0x80259D1C, 0xCC000000), (0x80259D20, 0xCC001000), (0x80259D18, 0xCC003000),
           (0x80259D24, S + 0x400)]
    for off in range(0, 0x600, 4):
        out.append((gx + off, rng.getrandbits(32)))
    out.append((gx + 0x5A8, rng.getrandbits(8) << 24 | rng.getrandbits(8) << 16 | rng.choice([0, 1]) << 8 | rng.getrandbits(8)))
    out.append((gx + 0x5AC, rng.choice([0, 1])))
    for off in range(0, 0x80, 4):
        out.append((S + 0x100 + off, rng.getrandbits(32)))
    for off in range(0, 0x60, 4):
        out.append((S + 0x400 + off, rng.getrandbits(32)))
    fifos = [S + 0x100, S + 0x140, 0]
    out += [(0x80259CE0, rng.choice(fifos)), (0x80259CE4, rng.choice(fifos)), (0x80259CE8, rng.getrandbits(32)),
            (0x80259CEC, rng.choice([0, 1]) << 24 | rng.getrandbits(24)), (0x80259CF0, rng.getrandbits(32)),
            (0x80259CF4, rng.choice([0, 0x80091AEC])), (0x80259CF8, rng.getrandbits(32)),
            (0x80259D00, rng.choice([0, 0x80091AEC])), (0x80259D04, rng.choice([0, 0x80091AEC])),
            (0x80259D08, rng.choice([0, 1]) << 24 | rng.getrandbits(24))]
    return out
