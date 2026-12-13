"""Mid-size CPlayer method tests (powerups, tornado, hazards): player S+0x10000 as in setup_plyrsmall plus the state
flags +0xB3E0 (tornado 0x2000 / concrete boots 0x40000), held-object byte +0xB3F1 (0xC7 = none), character +0xB383,
team +0xB382, anim frame +0x257C, weapon joint +0x8741 with joint positions +0x869C.., flags +0x8738 / +0x876C;
MGR = S+0x40000 with level info +0x518 -> S+0x41000 (+0x5BD level id, 0xC = the special one), scenery +0x2D878,
camera +0x2D87C."""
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
    fl(P + 0xAFD0, rng.uniform(0, 3))
    for off in range(0x869C, 0x869C + 0xC * 8, 4):
        fl(P + off, rng.uniform(-5, 5))
    w32(0x801A5B44, M)
    w32(M + 0x2D8D0, rng.choice([0, 0, 1]))
    for off in (0x2D894, 0x2D878, 0x2D87C):
        w32(M + off, rng.getrandbits(32))
    w32(M + 0x518, S + 0x41000)
    put(S + 0x41000 + 0x5BD, [rng.choice([0xC, 0xC, 3, 0])])
    w32(P + 0x8730, rng.getrandbits(32))
    w32(P + 0x8738, rng.getrandbits(32))
    w32(P + 0x876C, rng.choice([0, 1]))
    w32(P + 0xB3E0, rng.getrandbits(32) & ~0x42000 | rng.choice([0, 0x2000, 0x40000, 0x42000]))
    put(P + 0x8740, [rng.choice([0, 1, 0x16, 0x17, 0x18, 0x19, 0x2C, 0x2D, 0x2E, rng.randrange(0x60)])])
    put(P + 0x8741, [rng.randrange(8)])
    put(P + 0x257C, rng.choice([0, 1, 5, 10, 20, rng.randrange(60)]).to_bytes(2, "big"))
    put(P + 0xB36C, [rng.choice([0, 1, 1, 2, 2, 3])])
    put(P + 0xB382, [rng.randrange(4)])
    put(P + 0xB383, [rng.randrange(8)])
    put(P + 0xB385, [rng.choice([0, 1, 2, 3, 4, 0xFF])])
    put(P + 0xB386, [rng.choice([0, 1, 2, 3, 4, 0xFF])])
    put(P + 0xB3F1, [rng.choice([0xC7, 0xC7, 0, 3])])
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
