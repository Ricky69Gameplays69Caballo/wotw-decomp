"""Billboard tests: camera matrix at S+0x100, pool descriptor at 0x801F7D64 with emitters at S+0x5000 (texture set pointer,
frame, UV scale/offset, def index, particle count, live flag) and particles at S+0x7000 (position, size, UV, RGBA); texture
sets / headers as in setup_sprites.py at S+0x3000."""
import struct


def setup(rng, S):
    p = []

    def put(base, blob):
        blob = bytes(blob) + bytes(-len(blob) % 4)
        p.extend((base + i, struct.unpack_from(">I", blob, i)[0]) for i in range(0, len(blob), 4))

    put(S + 0x100, struct.pack(">16f", *[rng.uniform(-1, 1) for _ in range(16)]))
    tset = bytearray(0x30)
    struct.pack_into(">I", tset, 0x10, S + 0x3100)
    struct.pack_into(">I", tset, 0x20, S + 0x3200)
    put(S + 0x3000, tset)
    put(S + 0x3100, b"".join(struct.pack(">II", 0, rng.randrange(4)) for _ in range(4)))
    put(S + 0x3200, b"".join(struct.pack(">III", 0 if rng.random() < 0.15 else S + 0x3400 + 0x100 * i, 0, 0) for i in range(4)))
    for i in range(4):
        h = bytearray(rng.randbytes(0x2C))
        struct.pack_into(">I", h, 0x28, rng.choice([0, S + 0x3800 + 0x100 * i]))
        put(S + 0x3400 + 0x100 * i, h)
        e = bytearray(rng.randbytes(0x2C))
        e[1] = rng.choice([8, 9, 0xE])
        struct.pack_into(">I", e, 0x1C, rng.choice([0, S + 0x3C00]))
        put(S + 0x3800 + 0x100 * i, e)
    nE = rng.randrange(0, 4)
    em = bytearray()
    for i in range(nE):
        r = bytearray(32)
        struct.pack_into(">III4f", r, 0, 0, rng.randrange(4), S + 0x3000, *[rng.uniform(0, 2) for _ in range(4)])
        struct.pack_into(">HBB", r, 0x1C, rng.randrange(3), rng.randrange(0, 4), rng.choice([1, 1, 0]))
        em += r
    put(S + 0x5000, em)
    parts = b"".join(struct.pack(">6f4B", *[rng.uniform(-50, 50) for _ in range(3)], rng.uniform(0.1, 5), rng.uniform(0, 1), rng.uniform(0, 1),
                                 *rng.randbytes(4)) for _ in range(12))
    put(S + 0x7000, parts)
    put(0x801F7D64, struct.pack(">IHHIHHIIIIIII", 0, 0, 0, 0, 0, 0, 0, 0, S + 0x7000, S + 0x5000, nE, 0, 0))
    p += [(0x80188978, rng.choice([1, 1, 0])), (0x80188840, struct.unpack(">I", struct.pack(">f", rng.uniform(30, 90)))[0])]
    return p
