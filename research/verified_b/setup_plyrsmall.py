"""Small CPlayer method tests: player S+0x10000 (position +0xB300, facing +0xB2E8, velocities / forces +0xB2D0..+0xB340,
anim byte +0x8740, flags +0x8730, state byte +0xB36C, player / team bytes +0xB385 / +0xB386, opponent +0xB3A0 ->
S+0x20000 with its own position), MGR = S+0x40000 (+0x2D8D0 cutscene flag, +0x2D894 audio). Fields are collected
byte by byte so neighbouring bytes never overwrite each other."""
import struct

T = [0.0, 1.0, -1.0, 0.5, -0.5, 2.0, 10.0, -10.0]


def setup(rng, S):
    P, O, M = S + 0x10000, S + 0x20000, S + 0x40000
    mem = {}

    def put(addr, data):
        for i, b in enumerate(data):
            mem[addr + i] = b

    def w32(addr, v):
        put(addr, (v & 0xFFFFFFFF).to_bytes(4, "big"))

    def fl(addr, v):
        put(addr, struct.pack(">f", v))

    for base in (P, O):
        for off in range(0xB2D0, 0xB344, 4):
            fl(base + off, rng.choice(T + [rng.uniform(-3, 3)] * 4))
    w32(0x801A5B44, M)
    w32(M + 0x2D8D0, rng.choice([0, 0, 1]))
    w32(M + 0x2D894, rng.getrandbits(32))
    w32(P + 0x8730, rng.getrandbits(32))
    put(P + 0x8740, [rng.choice([0, 1, 0x16, 0x17, 0x18, 0x19, 0x2C, 0x2D, 0x2E, rng.randrange(0x60)])])
    put(P + 0xB36C, [rng.choice([0, 1, 1, 2])])
    put(P + 0xB385, [rng.choice([0, 1, 2, 3, 4, 0xFF])])
    put(P + 0xB386, [rng.choice([0, 1, 2, 3, 4, 0xFF])])
    w32(P + 0xB3A0, O)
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
