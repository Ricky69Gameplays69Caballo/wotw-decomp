"""RTTI dcast tests: class type_info at S+0x100 ({name, vptr, bases, nbases}), base type_infos at S+0x200 + 0x20*k whose
vtables (S+0x400) point the dcast slot (+0x14, delta +0x10) at stubs 0x8009D480 / 0x8009D484, the target type_info at S+0x300
with its own vtable (dcast stub 0x8009D488); base entries carry offset << 3 | virtual 4 | access bits; object at S+0x800."""
import struct


def setup(rng, S):
    p = []

    def put(base, blob):
        blob = bytes(blob) + bytes(-len(blob) % 4)
        p.extend((base + i, struct.unpack_from(">I", blob, i)[0]) for i in range(0, len(blob), 4))

    nb = rng.randrange(0, 4)
    put(S + 0x100, struct.pack(">IIII", 0x1234, S + 0x400, S + 0x180, nb))
    bases = b""
    for k in range(4):
        off = rng.choice([0, 4, 8, 0x10])
        bases += struct.pack(">II", S + 0x200 + 0x20 * k, (off << 3) | rng.choice([0, 4]) | rng.choice([1, 1, 0, 2]))
    put(S + 0x180, bases)
    for k in range(4):
        put(S + 0x200 + 0x20 * k, struct.pack(">II", 0x100 + k, S + 0x400 + 0x20 * (k % 2)))
    for k, fn in enumerate((0x8009D480, 0x8009D484)):
        put(S + 0x400 + 0x20 * k, bytes(0x10) + struct.pack(">hhI", rng.choice([0, 4]), 0, fn))
    put(S + 0x300, struct.pack(">II", 0x99, S + 0x480))
    put(S + 0x480, bytes(0x10) + struct.pack(">hhI", 0, 0, 0x8009D488))
    put(S + 0x800, struct.pack(">8I", *[S + 0x900 + 0x10 * i for i in range(8)]))
    return p
