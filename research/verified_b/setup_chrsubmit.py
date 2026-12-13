"""Skinned-submit tests: draw entry at S+0x100 (matrices at S+0x1000), instance at S+0x200 (model S+0x300, flags, slot count,
pre-pass flag), model geometry S+0x400 (hardware flag byte, vertex count, sections) with the section scan table at S+0x600 and
the matrix-slot index table at S+0x500; the model matrix pointer (S+0x9000) and the camera matrix live in the DOL bss."""
import struct


def setup(rng, S):
    p = []

    def put(base, blob):
        blob = bytes(blob) + bytes(-len(blob) % 4)
        p.extend((base + i, struct.unpack_from(">I", blob, i)[0]) for i in range(0, len(blob), 4))

    def fl(n, lo=-2.0, hi=2.0):
        return struct.pack(">%df" % n, *[rng.uniform(lo, hi) for _ in range(n)])

    put(S + 0x1000, fl(16 * 8))
    put(S + 0x9000, fl(4) + fl(16))
    put(0x801F7A8C, fl(16))
    draw = bytearray(0x140)
    struct.pack_into(">I", draw, 0x138, S + 0x1000)
    put(S + 0x100, draw)
    inst = bytearray(rng.randbytes(0x20))
    struct.pack_into(">I", inst, 0, S + 0x300)
    struct.pack_into(">I", inst, 0x10, rng.choice([0, 1]))
    inst[0x14] = rng.randrange(256)
    inst[0x15] = rng.randrange(0, 5)
    put(S + 0x200, inst)
    put(S + 0x300, struct.pack(">IIII", rng.randrange(1 << 32), rng.randrange(1 << 32), S + 0x400, S + 0x600))
    geo = bytearray(rng.randbytes(0x80))
    geo[0] = rng.choice([1, 1, 0, 2])
    struct.pack_into(">H", geo, 2, rng.randrange(0, 0x100))
    put(S + 0x400, geo)
    stop = rng.randrange(2, 6)
    scan = bytearray(0x40)
    for k in range(8): struct.pack_into(">I", scan, 8 * k, 0xFF if k == stop else rng.randrange(0x100))
    put(S + 0x600, scan)
    for k in range(2, 6): p.append((S + 0x400 + 8 * k + 0x1C, S + 0x500))
    put(S + 0x500, bytes(rng.randrange(8) for _ in range(8)))
    p.append((0x8018886C, S + 0x9000))
    return p
