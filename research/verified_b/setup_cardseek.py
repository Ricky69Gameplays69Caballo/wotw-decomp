"""__CARDSeek tests: card 0 control block (cBlock, sectorSize), CARDFileInfo at S+0x100 (chan 0, fileNo, offset, length, iBlock), currentDir at
S+0x10000 whose entries carry small lengths/startBlocks, and currentFat at S+0x12000 with block links mostly inside the valid range."""
import struct

CARD = 0x801EF950


def setup(rng, S):
    cblock = rng.choice([8, 0x10, 0x40])
    ss = rng.choice([0x2000, 0x2000, 0x4000])
    dirb = bytearray(0x2000)
    for n in range(127):
        struct.pack_into(">HH", dirb, n * 0x40 + 0x36, rng.randrange(0, cblock + 3), rng.randrange(0, 8))
    fat = bytearray(0x2000)
    for n in range(0x1000):
        struct.pack_into(">H", fat, 2 * n, rng.randrange(0, cblock + 2) if rng.random() < 0.97 else 0xFFFF)
    fi = struct.pack(">iiiiH", 0, rng.randrange(127), rng.choice([0, ss, 2 * ss, 3 * ss, 5 * ss, 0x100, -ss]), rng.choice([-1, 0, 0x200, 0x2000, 0x4000, 0x8000]), rng.randrange(0, cblock + 2)) + bytes(14)
    p = []
    for base, blob in ((S + 0x100, fi), (S + 0x10000, dirb), (S + 0x12000, fat)):
        p += [(base + i, struct.unpack_from(">I", blob, i)[0]) for i in range(0, len(blob), 4)]
    p += [(CARD + 0xC, ss), (CARD + 0x10, cblock << 16), (CARD + 0x84, S + 0x10000), (CARD + 0x88, S + 0x12000)]
    return p
