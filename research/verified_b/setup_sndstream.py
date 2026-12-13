"""Audio callback tests: stream entry at 0x8020921C (channel index list at S+0x100, mode mono/stereo/bad, positions, sizes,
flags), channel table at 0x80204E1C (0x98 stride: +0 voice, +4 voice header with play position at +0x1B2/+0x1B4), music stream
at 0x80204970 (voice records at S+0x200 / S+0x210, buffer positions, half state)."""
import struct


def setup(rng, S):
    p = []

    def put(base, blob):
        blob = bytes(blob) + bytes(-len(blob) % 4)
        p.extend((base + i, struct.unpack_from(">I", blob, i)[0]) for i in range(0, len(blob), 4))

    e = bytearray(rng.randbytes(0xF0))
    struct.pack_into(">II", e, 0, rng.choice([S + 0x100, S + 0x100, 0]), rng.choice([1, 1, 0]))
    for off, val in ((0x5C, rng.randrange(0x10000)), (0x60, rng.randrange(0x10000)), (0x6C, 0), (0x74, rng.choice([0, 1])),
                     (0x7C, rng.choice([0x100, 0x9000, 0x18000, 0x32345])), (0x80, rng.choice([1, 1, 0])), (0x8C, rng.choice([0, 1])),
                     (0x90, rng.choice([0, 1, 0, 1, 2])), (0x98, rng.choice([0, 1])), (0xA4, rng.choice([0, 1])),
                     (0xE8, rng.randrange(0x8000)), (0xEC, rng.choice([0, 1]))):
        struct.pack_into(">I", e, off, val)
    put(0x8020921C, e)
    put(S + 0x100, struct.pack(">II", rng.randrange(3), rng.randrange(3)))
    for i in range(3):
        put(0x80204E1C + 0x98 * i, struct.pack(">II", rng.randrange(1 << 32), rng.choice([0, S + 0x400 + 0x200 * i])))
        v = bytearray(0x1B8)
        struct.pack_into(">HH", v, 0x1B2, rng.randrange(4), rng.randrange(0x10000))
        put(S + 0x400 + 0x200 * i, v)
    m = bytearray(rng.randbytes(0xF0))
    struct.pack_into(">I", m, 0xC, rng.choice([0, 1, 1]))
    struct.pack_into(">I", m, 0x1C, rng.choice([0, 1]))
    struct.pack_into(">II", m, 0xB4, S + 0x200, S + 0x210)
    struct.pack_into(">II", m, 0xC4, rng.randrange(0x10000), rng.randrange(0x10000))
    struct.pack_into(">I", m, 0xDC, rng.choice([0, 1]))
    put(0x80204970, m)
    p += [(0x80259730, rng.choice([1, 1, 0])), (0x80259750, rng.randrange(100)), (0x80259720, rng.choice([0, 1]))]
    return p
