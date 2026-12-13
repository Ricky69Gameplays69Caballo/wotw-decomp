"""Powerup / gravity CPlayer tests: setup_plyrb3 plus powerup timers +0xB364 / +0xB368, hit flags +0xAFF8, attacker
+0xB394 -> opponent S+0x20000 (its +0xB3E0 / +0x87D8 / +0xB385), anim timer +0x8728, height +0xAFD8, MGR+0x2D880 ->
S+0x42000 (+0x4664 floor height), level ids 6 / 0xC. Base: CPlayer tests for concrete boots, pancake, render-volume, shutdown and tornado-process methods: player S+0x10000
(velocities / forces +0xB2D0..+0xB344, collision radius +0xAFD0, joints +0x869C.., flags +0x8730 / +0x8738 / +0x876C /
+0x87D8, anim +0x8740, powerup state +0xB36C, boots timer +0xB378, team +0xB380, team / character bytes +0xB382 /
+0xB383, active flag +0xB388, state flags +0xB3E0, held object +0xB3F1, render volume +0x4A4..+0x4E0, frame counters
+0x2582 / +0x258E, model pointer +0x80 -> S+0x30000); MGR = S+0x40000 (cutscene flag +0x2D8D0, level info +0x518,
team table +0x2D520 + team * 0x38 with mode byte +0x25, player count +0x2D874, per-player flags
MGR + 0x520 + i * 0xB400 + 0xB388). Fields are collected byte by byte."""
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
    for off in range(0x4A4, 0x4E4, 4):
        fl(P + off, rng.uniform(-5, 5))
    w32(P + 0x80, S + 0x30000)
    w32(0x801A5B44, M)
    w32(M + 0x2D8D0, rng.choice([0, 0, 1]))
    for off in (0x2D894, 0x2D878, 0x2D87C, 0x2D888):
        w32(M + off, rng.getrandbits(32))
    w32(M + 0x518, S + 0x41000)
    put(S + 0x41000 + 0x5BD, [rng.choice([0xC, 0xC, 3, 0])])
    w32(P + 0x8730, rng.getrandbits(32))
    w32(P + 0x8738, rng.getrandbits(32))
    w32(P + 0x876C, rng.choice([0, 1]))
    w32(P + 0x87D8, rng.choice([0, 0, 1]))
    w32(P + 0xB3E0, rng.getrandbits(32) & ~0xC2061 | rng.choice([0, 0x2000, 0x40000, 0x42000, 0x80000, 0x8000, 0x20, 1, 0x40, 0x60]))
    put(P + 0x8740, [rng.choice([0x28, 0x28, 0x17, 0x2D, rng.randrange(0x60)])])
    put(P + 0x8741, [rng.randrange(8)])
    put(P + 0x258E, rng.getrandbits(16).to_bytes(2, "big"))
    put(P + 0xB36C, [rng.choice([0, 1, 1, 2, 2, 3])])
    fl(P + 0xB378, rng.choice([0.0, 0.01, 0.02, 1.0, -1.0, rng.uniform(0, 2)]))
    team = rng.randrange(4)
    put(P + 0xB380, [team])
    put(M + 0x2D545 + team * 0x38, [rng.choice([0, 1, 2, 3, 4, 4, 5, 8, 9, 9, 10])])
    put(P + 0xB382, [rng.randrange(4)])
    put(P + 0xB383, [rng.choice([9, 9, 0, 1, 2, rng.randrange(8)])])
    w32(P + 0xB388, rng.choice([0, 1]))
    put(P + 0xB3F1, [rng.choice([0xC7, 0xC7, 0, 3])])
    w32(P + 0xB3A0, O)
    put(M + 0x2D874, [rng.randrange(5)])
    for i in range(4):
        w32(M + 0x520 + i * 0xB400 + 0xB388, rng.choice([0, 1]))
    fl(P + 0xB364, rng.choice([0.0, 0.01, 0.5, 2.0, -1.0, rng.uniform(0, 3)]))
    fl(P + 0xB368, rng.choice([0.0, 0.01, 0.5, 2.0, -1.0, rng.uniform(0, 3)]))
    w32(P + 0xAFF8, rng.getrandbits(32))
    w32(P + 0xB394, rng.choice([0, O, O]))
    w32(P + 0xB3A0, rng.choice([0, O, O]))
    w32(O + 0xB3E0, rng.getrandbits(32))
    w32(O + 0x87D8, rng.choice([0, 0, 1]))
    put(O + 0xB385, [rng.randrange(4)])
    fl(P + 0x8728, rng.choice([0.0, 0.5, 1.0, rng.uniform(0, 3)]))
    fl(P + 0xAFD8, rng.uniform(0, 5))
    w32(M + 0x2D880, S + 0x42000)
    fl(S + 0x42000 + 0x4664, rng.uniform(-5, 5))
    put(S + 0x41000 + 0x5BD, [rng.choice([6, 6, 0xC, 3])])
    put(P + 0x8740, [rng.choice([0x1C, 0x1D, 0x27, 0x12, 0x38, 0x39, 0x3A, 0x28, rng.randrange(0x60)])])
    put(P + 0xB36C, [rng.choice([0, 1, 2, 2, 2, 3, 0x63])])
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
