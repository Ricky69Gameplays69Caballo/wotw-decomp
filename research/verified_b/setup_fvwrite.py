"""__sfvwrite tests: FILE at S+0x100 (buffer S+0x2000, size, fill pointer / room, buffering mode bits LBF/NBF/SSTR, write
stub at 0x8009D480), uio at S+0x80 pointing at an iov list at S+0x40 (some empty entries) over text at S+0x1000 with newlines."""
import struct


def setup(rng, S):
    p = []

    def put(base, blob):
        blob = bytes(blob) + bytes(-len(blob) % 4)
        p.extend((base + i, struct.unpack_from(">I", blob, i)[0]) for i in range(0, len(blob), 4))

    text = bytes(rng.choice(b"abc\n\n xyz") for _ in range(0x600))
    put(S + 0x1000, text)
    iov = []
    total = 0
    for k in range(rng.randrange(1, 5)):
        n = rng.choice([0, 1, 5, 40, 300, 0x500])
        iov += [S + 0x1000 + rng.randrange(0x80), n]
        total += n
    if total == 0: iov[1] = 7; total = 7
    put(S + 0x40, struct.pack(">%dI" % len(iov), *iov))
    put(S + 0x80, struct.pack(">III", S + 0x40, len(iov) // 2, rng.choice([total, total, 0])))
    base = S + 0x2000
    size = rng.choice([0x40, 0x100, 0x400])
    used = rng.randrange(0, size)
    flags = rng.choice([0x8, 0x8 | 0x2, 0x8 | 0x1, 0x8 | 0x200, 0x8 | 0x1, 0x0])
    fp = bytearray(0x60)
    struct.pack_into(">IIIH", fp, 0, base + used, 0, (size - used) if not (flags & 1) else -size & 0xFFFFFFFF, flags)
    struct.pack_into(">II", fp, 0x10, rng.choice([base, base, 0]), size)
    struct.pack_into(">I", fp, 0x1C, rng.randrange(1 << 16))
    struct.pack_into(">I", fp, 0x24, S + 0x20 if rng.random() < 0.9 else S + 0x30)
    put(S + 0x20, struct.pack(">II", 0x7CA32B78, 0x4E800020))       # write: return n
    put(S + 0x30, struct.pack(">II", 0x3860FFFF, 0x4E800020))       # write: fail
    put(S + 0x100, fp)
    return p
