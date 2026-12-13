"""Card file system for CARDCheckExAsync: directory with 0-3 files whose block chains live in the FAT (mostly consistent, sometimes broken)."""
import struct

CARD = 0x801EF950


def setup(rng, S):
    wa = S + 0x10000
    cblock = rng.choice([0x20, 0x40])
    dirb = bytearray(b"\xff" * 0x2000)
    fat = bytearray(0x2000)
    free_blocks = list(range(5, cblock))
    rng.shuffle(free_blocks)
    for f in range(rng.choice([0, 1, 2, 3])):
        n = rng.randrange(1, 5)
        chain = [free_blocks.pop() for _ in range(n)]
        ent = 0x40 * rng.randrange(127)
        dirb[ent:ent + 0x40] = rng.randbytes(0x40)
        dirb[ent] = 0x47
        struct.pack_into(">HH", dirb, ent + 0x36, chain[0], n if rng.random() < 0.9 else n + 1)
        for i, b in enumerate(chain):
            struct.pack_into(">H", fat, 2 * b, chain[i + 1] if i + 1 < n else 0xFFFF)
    for b in free_blocks:                                 # stray (orphan) links in otherwise free blocks
        if rng.random() < 0.1: struct.pack_into(">H", fat, 2 * b, rng.choice([7, 0xFFFF, 0x3FFF]))
    struct.pack_into(">H", fat, 6, len(free_blocks) if rng.random() < 0.7 else 0)
    p = [(wa + 0x2000 + i, struct.unpack_from(">I", dirb, i)[0]) for i in range(0, 0x2000, 4)]
    p += [(wa + 0x4000 + i, struct.unpack_from(">I", dirb, i)[0]) for i in range(0, 0x2000, 4)]
    for base in (0x6000, 0x8000):
        p += [(wa + base + i, struct.unpack_from(">I", fat, i)[0]) for i in range(0, 0x2000, 4)]
    p += [(CARD + 0x10, cblock << 16), (CARD + 0x80, wa), (CARD + 0x84, rng.choice([0, wa + 0x2000, wa + 0x2000])),
          (CARD + 0x88, rng.choice([0, wa + 0x6000, wa + 0x6000]))]
    return p
