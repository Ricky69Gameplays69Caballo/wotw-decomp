"""GameOverRepositionCharacter tests: the player argument (args) is S+0x10000 or one of the four MGR player slots
(MGR = S+0x40000, slot i at MGR + 0x520 + i * 0xB400); every candidate gets mode flags +0xB3E0 (0x100 / 0x200 /
0x400), team / slot / pad bytes +0xB380..+0xB382, collision radius +0xAFD0 and random motion fields. MGR: player
count +0x2D874, level setup +0x518 -> S+0x41000 (+0x5BF mode, +0x5BD level 0..12), spawn table +0x4BC -> twelve
pointers to S+0x44000 + i * 0x20 (position and direction)."""
import struct

S0 = 0x81600000
M0 = S0 + 0x40000
CANDS = [S0 + 0x10000] + [M0 + 0x520 + i * 0xB400 for i in range(4)]


def args(rng):
    return rng.choice(CANDS)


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
    w32(M + 0x518, L)
    put(M + 0x2D874, [rng.choice([0, 1, 2, 3, 4, 4])])
    put(L + 0x5BF, [rng.choice([2, 0, 0, 1])])
    put(L + 0x5BD, [rng.randrange(13)])
    for i in range(12):
        w32(M + 0x4BC + 4 * i, S + 0x44000 + i * 0x20)
        for k in range(6):
            fl(S + 0x44000 + i * 0x20 + 4 * k, rng.uniform(-50, 50))
    for c in CANDS:
        w32(c + 0xB3E0, rng.getrandbits(32) & ~0x700 | rng.choice([0, 0x100, 0x200, 0x400, 0x200, 0x300]))
        put(c + 0xB380, [rng.randrange(4), rng.randrange(4), rng.randrange(4)])
        fl(c + 0xAFD0, rng.uniform(0, 3))
        w32(c + 0x8730, rng.getrandbits(32))
        for off in range(0xB2DC, 0xB324, 4):
            fl(c + off, rng.uniform(-5, 5))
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
