"""VI part 2 tests: shadow block 0x801EF5D8 (registers +0, shadow registers +0x78, frame-buffer / black words,
timing pointer +0x144 -> S+0x500), the pending / shadow 64-bit change masks and change modes, the current timing
0x80259BC0 -> S+0x500 (equalisation byte +0, pre/post-blanking +4..+0xA, lines per field +0x18, half-line width
+0x1A), the current tv mode 0x80259BC4 0..6, the display mode word 0x801EF6EC 0..2, and beam counters
0xCC00202C / 0xCC00202E (args gives hct, vct for __VIDisplayPositionToXY)."""
import struct


def args(rng):
    return rng.choice([1, 2, 100, 400, 0x359, 261, 262, 263, 265, 270, 280, 300, 311, 312, 313, rng.randrange(1, 0x7FF)])


def setup(rng, S):
    tm = S + 0x500
    lines = rng.choice([0x20D, 0x271, 0x20C])
    out = [(0x80259BC0, tm), (0x801EF5D8 + 0x144, tm), (0x80259BC4, rng.randrange(7)),
           (0x801EF6EC, rng.randrange(3)), (0x80259BA0, rng.choice([0, 1])), (0x80259BB0, rng.choice([0, 1])),
           (0x801EF5D8 + 0x120, rng.getrandbits(32)), (0x801EF5D8 + 0x130, rng.choice([0, 1]))]
    rec = struct.pack(">BBHHHHH", rng.choice([6, 5, 3]), 0, rng.choice([0xF0, 0x11C]), rng.choice([0x18, 0x23, 0x1A]),
                      rng.choice([0x19, 0x24, 0x1B]), rng.choice([3, 1, 2]), rng.choice([2, 0, 4]))
    rec += bytes(12) + struct.pack(">HH", lines, rng.choice([0x1AD, 0x1B0]))
    rec += bytes(4)
    for k in range(0, len(rec), 4):
        out.append((tm + k, int.from_bytes(rec[k:k + 4], "big")))
    for hi_addr, lo_addr in ((0x80259BA8, 0x80259BAC), (0x80259BB8, 0x80259BBC)):
        hi = lo = 0
        for _ in range(rng.choice([0, 1, 3])):
            n = rng.randrange(0x3B)
            if n < 32:
                hi |= 1 << (31 - n)
            else:
                lo |= 1 << (63 - n)
        out += [(hi_addr, hi), (lo_addr, lo)]
    for off in range(0, 0x100, 4):
        out.append((0x801EF5D8 + off, rng.getrandbits(32)))
    out.append((0xCC00202C, (rng.randrange(1, lines) << 16) | rng.randrange(1, 0x35A)))
    return out
