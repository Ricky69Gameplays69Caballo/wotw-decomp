"""PLYR_EventHandler tests: MGR = S+0x40000 with 0..4 player slots (MGR + 0x520 + i * 0xB400: score +0x87E0, active
+0xB388, team / slot / character bytes +0xB380 / +0xB381 / +0xB383, anim +0x8740, held object +0xB3F1, result flags
+0xB3E0 with 0x100 / 0x200 / 0x400), 1..4 teams (MGR + 0x2D520 + t * 0x38: member count +1, flag word +4, member
pointers +8..), game flags +0x2B0 / +0x2B4 / +0x16D00 / +0x2D8D0 / +0x2D8A8, level setup +0x518 -> S+0x41000
(+0x5BD level, +0x5BE / +0x5BF modes) and the frame rate word 0x800FC960. Fields are collected byte by byte."""
import struct


def setup(rng, S):
    M, L = S + 0x40000, S + 0x41000
    mem = {}

    def put(addr, data):
        for i, b in enumerate(data):
            mem[addr + i] = b

    def w32(addr, v):
        put(addr, (v & 0xFFFFFFFF).to_bytes(4, "big"))

    def fl(addr, v):
        put(addr, struct.pack(">f", v))

    w32(0x801A5B44, M)
    w32(0x800FC960, rng.choice([60, 60, 50, 30]))
    w32(M + 0x518, L)
    n = rng.choice([1, 2, 2, 3, 4, 4])
    put(M + 0x2D874, [n])
    nt = rng.choice([1, 2, 2, 3, 4])
    put(M + 0x2D875, [nt])
    for off in (0x2B0, 0x2D8D0, 0x2D8A8):
        w32(M + off, rng.choice([0, 0, 0, 1]))
    w32(M + 0x2B4, rng.choice([0, 1]))
    w32(M + 0x16D00, rng.choice([0, 0x100]))
    for off in (0x2D884, 0x2D88C, 0x2D894, 0x2D878, 0x2D87C):
        w32(M + off, S + 0x60000 + (off & 0xFF) * 0x100)
    put(L + 0x5BD, [rng.choice([0xA, 0xA, 3, 5])])
    put(L + 0x5BE, [rng.choice([0, 0, 1])])
    put(L + 0x5BF, [rng.choice([2, 0, 0, 1])])
    slots = [M + 0x520 + i * 0xB400 for i in range(4)]
    for o in slots:
        fl(o + 0x87E0, rng.choice([0.0, 1.0, 2.0, rng.uniform(0, 5)]))
        w32(o + 0xB388, rng.choice([1, 1, 0]))
        put(o + 0xB380, [rng.randrange(nt), rng.choice([0, 0, 1]), rng.randrange(4), rng.choice([9, 9, 0, 3])])
        put(o + 0x8740, [rng.choice([0x32, 0x32, 0, 7])])
        put(o + 0xB3F1, [rng.choice([0xC7, 0xC7, 2])])
        w32(o + 0xB3E0, rng.getrandbits(32) & ~0x700 | rng.choice([0x100, 0x200, 0x400, 0x200, 0]))
        w32(o + 0x8730, rng.getrandbits(32))
    flagged = rng.randrange(nt)
    for t in range(4):
        tm = M + 0x2D520 + t * 0x38
        k = rng.choice([1, 1, 2])
        put(tm + 1, [k])
        w32(tm + 4, 1 if t == flagged else rng.choice([0, 0, 1]))
        for j in range(2):
            w32(tm + 8 + 4 * j, rng.choice(slots))
    words = {}
    for a, b in mem.items():
        words.setdefault(a & ~3, {})[a & 3] = b
    out = []
    for wa, parts in words.items():
        base = list(rng.randbytes(4))
        for i, b in parts.items():
            base[i] = b
        out.append((wa, int.from_bytes(bytes(base), "big")))
    return out
