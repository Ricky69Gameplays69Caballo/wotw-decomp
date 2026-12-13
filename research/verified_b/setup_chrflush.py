"""CHR bucket-flush tests: every bucket list (globals) points at S+0x1000 holding up to 4 slots of the bucket's stride whose first
word is an entry (S+0x2000 + 0x200*i): object (S+0x8000: texture-record table at S+0x8100, count, scale, light flag), flags word,
model matrix, optional skinned draw record (S+0x6000: matrix-ready word, flags, eight texture-pair slots, animation table),
lights pointer. Texture records reference shader blocks (S+0xA000: display list, array table, vertex-descriptor list) and
texture pairs (S+0xB000) whose headers (S+0xC000) may carry CI extensions."""
import struct


def setup(rng, S):
    p = []

    def put(base, blob):
        blob = bytes(blob) + bytes(-len(blob) % 4)
        p.extend((base + i, struct.unpack_from(">I", blob, i)[0]) for i in range(0, len(blob), 4))

    def fl(n): return struct.pack(">%df" % n, *[rng.uniform(-2, 2) for _ in range(n)])

    # headers / extensions
    for i in range(3):
        h = bytearray(rng.randbytes(0x30))
        struct.pack_into(">I", h, 0x28, rng.choice([0, S + 0xC800 + 0x40 * i]))
        put(S + 0xC000 + 0x100 * i, h)
        e = bytearray(rng.randbytes(0x30))
        e[1] = rng.choice([8, 9, 0xE])
        struct.pack_into(">I", e, 0x1C, rng.choice([0, S + 0xCC00]))
        put(S + 0xC800 + 0x40 * i, e)
    for i in range(4):
        put(S + 0xB000 + 12 * i, struct.pack(">III", rng.choice([0, S + 0xC000, S + 0xC100, S + 0xC200]), 0, 0))
    # shader blocks: +0 dl, +4 size, +8 arrays, +0xC descriptor list
    for i in range(3):
        base = S + 0xA000 + 0x200 * i
        n = rng.randrange(1, 4)
        desc = bytearray()
        for k in range(n):
            desc += struct.pack(">II", rng.choice([9, 10, 11, 13, 0]), rng.choice([1, 2, 3]))
        desc += struct.pack(">II", 0xFF, 0)
        arrs = b"".join(struct.pack(">BBHI", rng.randrange(1, 16), 0, 0, rng.randrange(1 << 32)) for _ in range(n + 1))
        put(base, struct.pack(">IIII", rng.randrange(1 << 32), rng.randrange(0x400), base + 0x40, base + 0x100))
        put(base + 0x40, arrs)
        put(base + 0x100, desc)
    # texture records
    recs = bytearray()
    for i in range(6):
        r = bytearray(0x18)
        struct.pack_into(">IIIH", r, 0, S + 0xA000 + 0x200 * rng.randrange(3), 0, S + 0xB000 + 12 * rng.randrange(4), rng.choice([0, 1, 2, 3, 9, 0xFFFF]))
        r[0x14] = rng.randrange(4)
        recs += r
    put(S + 0x8100, recs)
    obj = bytearray(rng.randbytes(0x40))
    struct.pack_into(">II", obj, 0x20, S + 0x8100, rng.randrange(0, 4))
    struct.pack_into(">f", obj, 0x2C, rng.uniform(0.5, 2))
    put(S + 0x8000, obj)
    put(S + 0x8040, struct.pack(">II", 0, 0) + bytes(0x38))     # object without textures
    # skinned draw records
    for i in range(2):
        d = bytearray(rng.randbytes(0x140))
        struct.pack_into(">H", d, 0xC2, rng.choice([0, 1, 0x8000, 0x8001]))
        for k in range(8): struct.pack_into(">I", d, 0x9C + 4 * k, rng.choice([0, S + 0xB000 + 12 * rng.randrange(4)]))
        struct.pack_into(">I", d, 0xBC, S + 0x6800)
        struct.pack_into(">I", d, 0x138, rng.choice([0, 1]))
        put(S + 0x6000 + 0x200 * i, d)
    anim = bytearray(0x20)
    struct.pack_into(">II", anim, 0xC, rng.randrange(0, 5), S + 0x6900)
    put(S + 0x6800, anim)
    tbl = b"".join(struct.pack(">Ii", S + 0x6A00, rng.choice([-1, -0x7FFF0000 | rng.randrange(4), 3])) for _ in range(6))
    put(S + 0x6900, tbl)
    put(S + 0x6A00, struct.pack(">8I", *([0] * 8)) + struct.pack(">I", S + 0xB000))
    # entries and bucket list
    for i in range(4):
        e = bytearray(rng.randbytes(0xA0))
        struct.pack_into(">II", e, 0, rng.choice([S + 0x8000, S + 0x8000, S + 0x8040, 0]), 0)
        struct.pack_into(">I", e, 0xC, rng.choice([0, 0x10000000, 0x20000000, 0x40000000, 0x08000000, 0x78000000]))
        e[0x10:0x50] = fl(16)
        struct.pack_into(">II", e, 0x94, rng.choice([0, 0, S + 0x6000, S + 0x6200]), rng.randrange(1 << 32))
        put(S + 0x2000 + 0x200 * i, e)
    lst = bytearray(0x100)
    stride = 0x40
    for i in range(4):
        for st in (4, 8, 12, 16, 0x20, 0x40):
            pass
    # the parser does not know the stride; put the entry pointer at every 4-byte slot of a run so any stride works
    entries = [S + 0x2000 + 0x200 * rng.randrange(4) for _ in range(64)]
    for i in range(64): struct.pack_into(">I", lst, 4 * i, entries[i])
    put(S + 0x1000, lst)
    for a in (0x8018882C, 0x801F7BCC, 0x80188834, 0x80188830, 0x80188838): p.append((a, S + 0x1000))
    for m in range(6): p.append((0x80188810 + 4 * m, rng.randrange(0, 4)))
    p += [(0x80188804, rng.randrange(3)), (0x80188808, rng.randrange(3)), (0x80188800, rng.choice([0, 0, 1])),
          (0x80188870, rng.randrange(1 << 32)), (0x801887FC, rng.choice([0, 1]))]
    put(0x801F7A8C, fl(16))
    return p
