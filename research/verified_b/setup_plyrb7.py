"""Target-selection tests: setup_plyrb6 plus a filled target list +0xB394.. (MGR slots or the opponent, count
+0xB392 0..4), current target +0xB3A0, model matrix +0x80 -> S+0x30000 (+0 / +8), team bytes and positions of
every candidate near the player. Base: Flying-object hit tests: setup_plyrb5 plus the thrown object S+0x50000 (owner kind +0x1B94 -> S+0x51000 byte +0x85,
thrower slot +0x1BA5, kind +0x1BA7 / +0x1BA9, combo id +0x1BAA, velocity +0x1B60 / +0x1B68), combo flags +0xB3EC on
the player and the MGR slots, level byte +0x5BF. Base: Model-height / target-list / knock-back CPlayer tests: setup_plyrb4 plus joint heights +0x1F4 + i * 0xD0 (and
+0x210..), +0x124 / +0x140 / +0x494, reference +0x129C -> S+0x43000, flag +0xB3E6, buffer byte +0x498, MGR flags
+0x2D8CC / +0x2D89C / +0x2D8AC, the four MGR player slots (active / targetable / grab / lock-on fields and positions),
lock-on +0xB3C0 / +0xB3BC, knock-back timer +0x8724 and contact point +0xAFCC. Base: Powerup / gravity CPlayer tests: setup_plyrb3 plus powerup timers +0xB364 / +0xB368, hit flags +0xAFF8, attacker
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
    for off in (0x124, 0x140, 0x494, 0x8724, 0xAFCC):
        fl(P + off, rng.choice([0.0, 1.0, 5.0, rng.uniform(-2, 8)]))
    for i in range(4):
        fl(P + 0x1F4 + i * 0xD0, rng.choice([0.0, 4.0, rng.uniform(-2, 8)]))
        fl(P + 0x210 + i * 0xD0, rng.uniform(-2, 8))
    w32(P + 0x129C, S + 0x43000)
    fl(S + 0x43034, rng.choice([0.0, 1.0, rng.uniform(-2, 8)]))
    put(P + 0xB3E6, rng.choice([0, 0, 1]).to_bytes(2, "big"))
    put(P + 0x498, [rng.choice([0, 1, 2, 0xFF])])
    for off in (0x2D8CC, 0x2D89C, 0x2D8AC):
        w32(M + off, rng.choice([0, 0, 1]))
    put(S + 0x41000 + 0x5BD, [rng.choice([6, 9, 9, 0xC, 3])])
    slots = [M + 0x520 + i * 0xB400 for i in range(4)]
    for o in slots:
        w32(o + 0xB388, rng.choice([0, 1, 1]))
        w32(o + 0xB38C, rng.choice([0, 1, 1]))
        w32(o + 0xB3E0, rng.choice([0, 4, 0, 0x2000]))
        w32(o + 0x87B8, rng.choice([0, P, 0]))
        put(o + 0xB3C0, [rng.choice([0, 1])])
        w32(o + 0xB3BC, rng.choice([P, O, 0]))
        for k in range(3):
            fl(o + 0xB2F4 + 4 * k, rng.uniform(-5, 5))
    put(P + 0xB3C0, [rng.choice([0, 1])])
    w32(P + 0xB3BC, rng.choice(slots + [O]))
    w32(O + 0xB3BC, rng.choice([P, O]))
    put(O + 0xB380, [rng.randrange(4)])
    w32(P + 0x8738, rng.getrandbits(32))
    put(M + 0x2D874, [rng.randrange(5)])
    put(P + 0x8740, [rng.choice([0x28, 0x36, 0x37, 0x42, 0x43, 0, 1, 0x17, rng.randrange(0x60)])])
    X = S + 0x50000
    w32(X + 0x1B94, S + 0x51000)
    put(S + 0x51085, [rng.choice([0, 1, 2, 2, 3, 4, 5])])
    put(X + 0x1BA5, [rng.randrange(4)])
    put(X + 0x1BA7, [rng.choice([0, 1, 3, 3])])
    put(X + 0x1BA9, [rng.choice([0, 1, 2, 3, 4])])
    put(X + 0x1BAA, [rng.choice([0x63, 0x63, 0, 1, 2])])
    fl(X + 0x1B60, rng.uniform(-3, 3))
    fl(X + 0x1B68, rng.uniform(-3, 3))
    put(P + 0xB3EC, [rng.choice([0, 1])])
    for o in slots:
        put(o + 0xB3EC, [rng.choice([0, 1])])
    put(S + 0x41000 + 0x5BF, [rng.choice([2, 2, 0, 1])])
    put(S + 0x41000 + 0x5BD, [rng.randrange(13)])
    put(P + 0xB380, [rng.choice([1, 1, 0, 2, 3])])
    put(P + 0xB383, [rng.choice([9, 9, 0, 1, 2, rng.randrange(8)])])
    put(P + 0x8740, [rng.choice([0x28, 0x36, 0x37, 0x42, 0x43, 0x12, 0x40, 0x3E, 0, 1, 0x17, rng.randrange(0x60)])])
    cands = slots + [O]
    for o in cands:
        put(o + 0xB380, [rng.randrange(3)])
        for k in range(3):
            fl(o + 0xB300 + 4 * k, rng.choice([0.0, rng.uniform(-6, 6), rng.uniform(-6, 6)]))
        w32(o + 0xB3E0, rng.choice([0, 4, 0, 0x2000]))
    for k in range(3):
        fl(P + 0xB300 + 4 * k, rng.choice([0.0, rng.uniform(-3, 3)]))
    fx = rng.uniform(-1, 1)
    fl(P + 0xB2E8, fx)
    fl(P + 0xB2F0, rng.choice([1 - abs(fx), abs(fx) - 1, rng.uniform(-1, 1)]))
    fl(S + 0x30000, rng.uniform(-1, 1))
    fl(S + 0x30008, rng.uniform(-1, 1))
    put(P + 0xB392, [rng.randrange(4)])   # a 4th entry would be +0xB3A0, which the function clears first
    for i in range(4):
        w32(P + 0xB394 + 4 * i, rng.choice(cands))
    w32(P + 0x87B8, rng.choice([0, O]))
    put(P + 0xB3EC, [rng.choice([0, 0, 0, 1])])
    put(P + 0x8740, [rng.choice([0x31, 0x31, 0, 1, rng.randrange(0x60)])])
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
