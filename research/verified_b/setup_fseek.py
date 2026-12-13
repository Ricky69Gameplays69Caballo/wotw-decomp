"""newlib fseek tests: FILE at S+0x100 with random mode flags, buffer pointers inside S+0x1000.., optional ungetc buffer, seek
function = the real __sseek address (stubbed) or another stub or NULL, _data = reent at S+0x400 (or NULL -> _impure_ptr)."""
import struct


def setup(rng, S):
    p = []

    def put(base, blob):
        blob = bytes(blob) + bytes(-len(blob) % 4)
        p.extend((base + i, struct.unpack_from(">I", blob, i)[0]) for i in range(0, len(blob), 4))

    base = S + 0x1000
    fp = bytearray(0x60)
    flags = 0
    for bit in (0x2, 0x4, 0x8, 0x10, 0x20, 0x100, 0x400, 0x800, 0x1000, 0x2000):
        if rng.random() < (0.5 if bit in (0x4, 0x400) else 0.15): flags |= bit
    r = rng.randrange(0, 0x400)
    pp = base + rng.randrange(0, 0x400)
    struct.pack_into(">IIIHh", fp, 0, rng.choice([pp, pp, 0]), r, 0, flags, rng.choice([3, 3, -1]))
    struct.pack_into(">I", fp, 0x10, rng.choice([base, base, 0]))
    struct.pack_into(">I", fp, 0x1C, rng.randrange(1 << 16))
    struct.pack_into(">I", fp, 0x14, rng.randrange(0x40, 0x400))
    struct.pack_into(">I", fp, 0x20, 0x8009D480)                       # _read (stub) for __srefill
    struct.pack_into(">I", fp, 0x28, rng.choice([0x800C874C, 0x800C874C, 0x8009D480, 0]))
    struct.pack_into(">I", fp, 0x30, rng.choice([0, 0, base + 0x800]))
    struct.pack_into(">II", fp, 0x38, base + rng.randrange(0x400), rng.randrange(0, 4))
    struct.pack_into(">II", fp, 0x54, rng.choice([0x400, 0x200]), rng.randrange(0, 0x10000))
    struct.pack_into(">I", fp, 0x5C, rng.choice([S + 0x400, S + 0x400, 0]))
    put(S + 0x100, fp)
    put(S + 0x400, struct.pack(">I", 0) + bytes(0x34) + struct.pack(">I", rng.choice([0, 1, 1])))
    p.append((0x802594CC, S + 0x400))
    return p
