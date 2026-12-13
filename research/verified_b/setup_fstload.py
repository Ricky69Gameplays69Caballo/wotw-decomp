"""fstload tests: two disk IDs at S+0x100 / S+0x140 that are equal, differ in one field, have empty name / company
fields or 0xFF disk / version bytes; the loader state word 0x80259B20 (0..3, -1), BB2 pointer 0x80259B24 -> S+0x200
with random lengths, the ID pointer 0x80259B28, the read callback 0x80259B18 (null or a stub) and the low-memory disk
ID 0x80000000..0x80000008."""


def setup(rng, S):
    base = bytes(rng.choice(b"GTJE5L") for _ in range(4)) + b"5L" + bytes([rng.choice([0, 1, 0xFF]), rng.choice([0, 1, 0xFF])])
    other = bytearray(base)
    k = rng.randrange(10)
    if k < 8:
        other[k] = rng.choice([0, 0xFF, other[k] ^ 1])
    if rng.random() < 0.2:
        other[0] = 0
    out = []
    for addr, data in ((S + 0x100, base), (S + 0x140, bytes(other))):
        out += [(addr, int.from_bytes(data[:4], "big")), (addr + 4, int.from_bytes(data[4:8], "big"))]
    out += [(0x80259B20, rng.choice([0, 1, 2, 3, 0xFFFFFFFF])), (0x80259B24, S + 0x200), (0x80259B28, S + 0x240),
            (0x80259B18, rng.choice([0, 0x800AE250])),
            (S + 0x204, rng.getrandbits(20)), (S + 0x208, rng.getrandbits(20)), (S + 0x20C, rng.getrandbits(32)),
            (S + 0x210, 0x81700000 - (rng.getrandbits(16) << 4)),
            (0x80000000, rng.getrandbits(32)), (0x80000004, rng.getrandbits(32)), (0x80000008, rng.choice([0, 1]) << 24)]
    return out
