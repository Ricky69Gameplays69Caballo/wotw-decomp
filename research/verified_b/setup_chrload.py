"""Character-file loader tests: the PPC read callback at S+0x20 (as in setup_gadfile.py) streams from a cursor at S+0x10 over a synthetic
file at S+0x10000: 16-byte header (u16 frames, u16 count, start/end offsets of block 1, flags), block 1, count 16-byte entries
(u16 children, u16 size, two pointers into the final block), then the final block whose child records start with a pointer."""
import struct


def _code(S):
    cur = S + 0x10
    hi, lo = (cur + 0x8000) >> 16, cur & 0xFFFF
    return [0x3CC00000 | hi, 0x80A60000 | lo, 0x2C040000, 0x4182001C, 0x88E50000, 0x98E30000,
            0x38630001, 0x38A50001, 0x3884FFFF, 0x4BFFFFE4, 0x90A60000 | lo, 0x4E800020]


def setup(rng, S):
    frames = rng.randrange(1, 4)
    count = rng.randrange(0, 4)
    size1 = rng.choice([0, 0x10, 0x24])
    start = rng.randrange(0x40)
    flags = rng.randrange(16)
    pos0 = rng.choice([0x100, 0x101, 0x102, 0x103])            # what the stubbed header parser reports
    base = pos0 + 0x10 + size1 + count * 16                     # stream position of the final block
    cnts = [rng.randrange(0, 3) for _ in range(count)]
    s1 = [4 * rng.randrange(0, 8) for _ in range(count)]
    total = sum(s1) + 32 * sum(cnts) + sum(c * frames * 14 for c in cnts)
    ents = bytearray()
    off = 0
    for k in range(count):
        ents += struct.pack(">HHHHII", rng.randrange(0x10000), cnts[k], s1[k], rng.randrange(0x10000), base + off, base + rng.randrange(max(total, 1)))
        off += 32 * cnts[k]
    fin = bytearray(rng.randbytes(total))
    for j in range(off // 32):
        struct.pack_into(">I", fin, 32 * j, base + rng.randrange(max(total, 1)))
    blob = struct.pack(">HHIII", frames, count, start, start + size1, flags) + rng.randbytes(size1) + bytes(ents) + bytes(fin) + rng.randbytes(8)
    blob += bytes(-len(blob) % 4)
    p = [(S + 0x10, S + 0x10000)] + [(S + 0x20 + 4 * i, w) for i, w in enumerate(_code(S))]
    p += [(S + 0x10000 + i, struct.unpack_from(">I", blob, i)[0]) for i in range(0, len(blob), 4)]
    p += [(S + 0x8, pos0)]                                     # value the header-parser stub hands back (see manifest stub)
    return p
