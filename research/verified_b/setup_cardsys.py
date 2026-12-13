"""Memory-card system area for the CARDCheck tests: card 0 control block points at a work area (S+0x10000) whose directory blocks (1, 2) and
FAT blocks (3, 4) carry valid or invalid checksums; currentDir/currentFat point at one of them or are NULL."""
import struct

CARD = 0x801EF950


def _sum(block, n):
    c = ci = 0
    for i in range(0, n, 2):
        v = struct.unpack_from(">H", block, i)[0]
        c = (c + v) & 0xFFFF
        ci = (ci + (~v & 0xFFFF)) & 0xFFFF
    return (0 if c == 0xFFFF else c), (0 if ci == 0xFFFF else ci)


def setup(rng, S):
    wa = S + 0x10000
    p = []
    blocks = {}
    cblock = rng.choice([0, 5, 0x10, 0x40, 0x80])
    for b in (1, 2, 3, 4):
        blk = bytearray(rng.randbytes(0x2000))
        if b >= 3:                                         # FAT: checksum over bytes 4..0x2000 stored at +0/+2, checkCode at +4, free count at +6
            for n in range(5, cblock):
                if rng.random() < 0.4: struct.pack_into(">H", blk, 2 * n, 0)
            free = sum(1 for n in range(5, cblock) if struct.unpack_from(">H", blk, 2 * n)[0] == 0)
            struct.pack_into(">hH", blk, 4, rng.randrange(-5, 5), free if rng.random() < 0.8 else free + 1)
            c, ci = _sum(blk[4:], 0x1FFC)
            if rng.random() < 0.8: struct.pack_into(">HH", blk, 0, c, ci)
        else:                                              # directory: check record at +0x1FC0 (checkCode +0x3A, sums +0x3C/+0x3E) over 0x1FFC bytes
            struct.pack_into(">h", blk, 0x1FFA, rng.randrange(-5, 5))
            c, ci = _sum(blk, 0x1FFC)
            if rng.random() < 0.8: struct.pack_into(">HH", blk, 0x1FFC, c, ci)
        blocks[b] = blk
        base = wa + 0x2000 * b
        p += [(base + i, struct.unpack_from(">I", blk, i)[0]) for i in range(0, 0x2000, 4)]
    p += [(CARD + 0x10, cblock << 16), (CARD + 0x80, wa), (CARD + 0x84, rng.choice([0, wa + 0x2000, wa + 0x4000])), (CARD + 0x88, rng.choice([0, wa + 0x6000, wa + 0x8000]))]
    return p
