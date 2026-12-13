"""CARDCreate/CARDOpen-style tests: card 0 control block with sectorSize 0x2000, diskID at S+0x100 ("GTJE" / "5L"), currentDir at S+0x10000 holding
127 entries that are free (0xFF), foreign, or ours with a name that may equal the requested file name at S+0x200 (sometimes longer than 32 chars),
and currentFat at S+0x12000 with a random free-block count."""
import struct

CARD = 0x801EF950
NAMES = [b"save0", b"save1", b"WotW_data", b"x" * 31, b"y" * 32, b"z" * 33]


def setup(rng, S):
    p = []
    name = rng.choice(NAMES)
    nb = bytearray(0x40)
    nb[:len(name)] = name
    disk = bytearray(b"GTJE5L" + bytes(26))
    dirb = bytearray(0x2000)
    dup = rng.choice([0, 0, 0.02])
    for n in range(127):
        e = bytearray(0x40)
        r = rng.random()
        if r < 0.5 and rng.random() < 0.9:
            e[0] = 0xFF
        else:
            e[0:4] = b"GTJE" if rng.random() < 0.8 else b"GXXE"
            e[4:6] = b"5L" if rng.random() < 0.8 else b"01"
            fn = name if rng.random() < dup else rng.choice([x for x in NAMES if x[:32] != name[:32]])
            e[8:8 + min(32, len(fn))] = fn[:32]
        e[0x38:0x3A] = struct.pack(">H", rng.randrange(0x10000))
        dirb[n * 0x40:(n + 1) * 0x40] = e
    if rng.random() < 0.1:                                 # directory full of foreign files: no free slot
        for n in range(127): dirb[n * 0x40] = 0x47
    fat = bytearray(rng.randbytes(0x40))
    struct.pack_into(">H", fat, 6, rng.choice([0, 1, 2, 5, 0x40]))
    for base, blob in ((S + 0x200, nb), (S + 0x100, disk), (S + 0x10000, dirb), (S + 0x12000, fat)):
        p += [(base + i, struct.unpack_from(">I", blob, i)[0]) for i in range(0, len(blob), 4)]
    p += [(CARD + 0xC, 0x2000), (CARD + 0x84, S + 0x10000), (CARD + 0x88, S + 0x12000), (CARD + 0x10C, S + 0x100)]
    return p
