"""CPlayer::Reset tests: player S+0x10000 (team +0xB380 kept inside the team count, slot +0xB381 0..2, pad / skin /
combo bytes, collision radius +0xAFD0, camera target +0xB330); MGR = S+0x40000 with player count +0x2D874, team count
+0x2D875, team member counts (MGR + 0x2D521 + t * 0x38) and flags (+0x2D548 + t * 0x38), level setup +0x518 ->
S+0x41000 (+0x5BF mode, +0x5CC fixed-pair layout) and the spawn table +0x4BC -> twelve points S+0x44000 + i * 0x20."""
import struct


def setup(rng, S):
    P, M, L = S + 0x10000, S + 0x40000, S + 0x41000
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
    w32(M + 0x2D894, rng.getrandbits(32))
    n = rng.choice([1, 2, 3, 3, 4, 4, 4, 5])
    tc = rng.choice([2, 2, 3, 3, 3, 4, 1])
    put(M + 0x2D874, [n])
    put(M + 0x2D875, [tc])
    put(L + 0x5BF, [rng.choice([2, 0, 0, 0, 1])])
    w32(L + 0x5CC, rng.choice([0, 0, 0, 1]))
    for t in range(4):
        put(M + 0x2D521 + t * 0x38, [rng.choice([1, 2, 2, 3])])
        w32(M + 0x2D548 + t * 0x38, rng.choice([0, 1]))
    for i in range(12):
        w32(M + 0x4BC + 4 * i, S + 0x44000 + i * 0x20)
        for k in range(6):
            fl(S + 0x44000 + i * 0x20 + 4 * k, rng.uniform(-50, 50))
    t = rng.randrange(min(max(tc, 1), 4)) if rng.random() < 0.9 else rng.randrange(4)
    if tc in (2, 3) and t >= tc:
        t = rng.randrange(tc)
    put(P + 0xB380, [t, rng.randrange(3), rng.randrange(4), rng.randrange(4)])
    put(P + 0xB3EC, [rng.choice([0, 1])])
    fl(P + 0xAFD0, rng.uniform(0, 3))
    for k in range(3):
        fl(P + 0xB330 + 4 * k, rng.uniform(-9, 9))
    w32(P + 0xB3E0, rng.getrandbits(32))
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
