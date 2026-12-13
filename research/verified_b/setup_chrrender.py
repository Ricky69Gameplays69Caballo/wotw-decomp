"""CHR draw-list tests: draw list at S+0x10000 (count/max/light globals in the DOL bss), character at S+0x1000 (LOD tables,
material chain at +0x18, joint count at +0x30) and instance at S+0x100 (model, texture-animation object at S+0x6000, eight slot
indices, LOD, joint set, flags). Each draw entry's first word points at a model whose byte +0x30 carries the light flag."""
import struct


def setup(rng, S):
    p = []

    def put(base, blob):
        blob = bytes(blob) + bytes(-len(blob) % 4)
        p.extend((base + i, struct.unpack_from(">I", blob, i)[0]) for i in range(0, len(blob), 4))

    put(S + 0x10000, rng.randbytes(0x13C * 4))
    for c in range(4):
        p.append((S + 0x10000 + 0x13C * c, S + 0x5000 + 0x40 * c))
    put(S + 0x5000, rng.randbytes(0x100))
    nlod = rng.randrange(1, 4)
    chr_ = bytearray(rng.randbytes(0x40))
    struct.pack_into(">HH", chr_, 0, rng.choice([0, 1]), nlod)
    struct.pack_into(">I", chr_, 8, 0 if rng.random() < 0.1 else S + 0x2000)
    struct.pack_into(">I", chr_, 0x14, S + 0x3000)
    struct.pack_into(">I", chr_, 0x18, S + 0x3800)
    struct.pack_into(">H", chr_, 0x30, rng.randrange(1, 5))
    put(S + 0x1000, chr_)
    put(S + 0x2000, rng.randbytes(0x9C * 4))
    put(S + 0x3800, struct.pack(">I", S + 0x3900))
    put(S + 0x3900, struct.pack(">III", 0, 0, S + 0x3A00))
    put(S + 0x3A00, bytes([rng.choice([0, 1, 2])]) + bytes(3))
    n = rng.randrange(0, 6)
    obj = bytearray(0x24)
    struct.pack_into(">H", obj, 6, n)
    struct.pack_into(">I", obj, 0x10, S + 0x6100)
    struct.pack_into(">I", obj, 0x20, rng.randrange(1 << 32))
    put(S + 0x6000, obj)
    put(S + 0x6100, rng.randbytes(0x40))
    inst = bytearray(rng.randbytes(0x70))
    struct.pack_into(">II", inst, 0, rng.randrange(1 << 32), 0 if rng.random() < 0.3 else S + 0x6000)
    for k in range(8): struct.pack_into(">H", inst, 8 + 2 * k, rng.randrange(0, 8))
    struct.pack_into(">HBBH", inst, 0x22, rng.randrange(0, 5), rng.choice([0xFF, 0, 3]), 0, rng.randrange(0x10000))
    put(S + 0x100, inst)
    put(S + 0x7000, rng.randbytes(0x100))
    put(S + 0x8000, rng.randbytes(0x100))
    p += [(0x80188638, rng.randrange(0, 4)), (0x801888BC, rng.choice([2, 4])), (0x8018863C, S + 0x10000),
          (0x80188644, rng.choice([0, S + 0x7000])), (0x80188648, rng.choice([0, 0, S + 0x7400]))]
    return p
