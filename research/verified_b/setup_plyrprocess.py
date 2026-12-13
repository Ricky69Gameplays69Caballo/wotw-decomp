"""CPlayer::Process tests: player S+0x10000 with positions inside / outside the arena box, all per-frame timers and
flags near their edges (+0xB390 knock-out, +0xB3E4 / +0xB3E6 / +0xB3E8 / +0xB3EA countdowns, +0xB3CC / +0xB3C8 /
+0xB3D0 float timers, +0xB3E0 mode flags), CPU or pad control (+0xB3EC), character stats +0xB2D4..+0xB2D6, motion
fields, grab target +0xB3A0 -> S+0x20000, model matrix +0x80 -> S+0x30000; MGR = S+0x40000 (cutscene / pause /
time-up flags, team flags +0x2D548 / partner +0x2D540, level setup +0x518 -> S+0x41000, players in the MGR slots,
scenery +0x2D878 -> S+0x45000 camera points, hud +0x2D88C -> S+0x46000, spawn table +0x4BC). Byte map."""
import struct

T = [0.0, 0.0, 1.0, -1.0, 0.5, 2.0]


def setup(rng, S):
    P, O, M, L = S + 0x10000, S + 0x20000, S + 0x40000, S + 0x41000
    mem = {}

    def put(addr, data):
        for i, b in enumerate(data):
            mem[addr + i] = b

    def w32(addr, v):
        put(addr, (v & 0xFFFFFFFF).to_bytes(4, "big"))

    def w16(addr, v):
        put(addr, (v & 0xFFFF).to_bytes(2, "big"))

    def fl(addr, v):
        put(addr, struct.pack(">f", v))

    w32(0x801A5B44, M)
    w32(0x800FC960, 60)
    w32(M + 0x518, L)
    w32(M + 0x4FC, S + 0x47000)
    w32(M + 0x2D878, S + 0x45000)
    w32(M + 0x2D88C, S + 0x46000)
    for off in (0x2D894, 0x2D884):
        w32(M + off, rng.getrandbits(32))
    w32(M + 0x2D8D0, rng.choice([0, 0, 0, 0, 1, 2]))
    w32(M + 0x2D89C, rng.choice([0, 0, 0, 1]))
    w32(M + 0x2D8D4, rng.choice([0, 0, 0, 1]))
    for t in range(4):
        w32(M + 0x2D548 + t * 0x38, rng.choice([0, 0, 0, 1]))
        w32(M + 0x2D540 + t * 0x38, rng.choice([O, P]))
    put(L + 0x5BD, [rng.choice([0xA, 6, 6, 4, 9, 3])])
    put(L + 0x5BE, [rng.choice([0, 1])])
    put(L + 0x5BF, [rng.choice([2, 0, 0, 1])])
    w32(L + 0x5CC, rng.choice([0, 1]))
    w32(L + 0x5D0, rng.choice([0, 1]))
    for i in range(4):
        put(M + 0x2C0 + i, [rng.randrange(3)])
    put(M + 0x2CA, [rng.randrange(3)])
    put(M + 0x2D874, [rng.choice([1, 2, 2, 3, 4])])
    put(M + 0x2D875, [rng.choice([1, 2, 2, 3, 4])])
    for i in range(4):
        o = M + 0x520 + i * 0xB400
        w32(o + 0xB3E0, rng.choice([0, 0x200, 0x100, 0x200]))
        put(o + 0xB3F1, [rng.choice([0xC7, 0xC7, 3])])
        w32(o + 0xB388, rng.choice([0, 1, 1]))
        put(o + 0xB383, [rng.randrange(4)])
    for i in range(12):
        w32(M + 0x4BC + 4 * i, S + 0x44000 + i * 0x20)
        for k in range(6):
            fl(S + 0x44000 + i * 0x20 + 4 * k, rng.uniform(-50, 50))
    for off in range(0x2EC, 0x304, 4):
        fl(S + 0x45000 + off, rng.uniform(-20, 20))
    # player
    for off in range(0xB2D8 & ~3, 0xB348, 4):
        fl(P + off, rng.choice(T + [rng.uniform(-3, 3)] * 3))
    fl(P + 0xB300, rng.choice([0.0, 100.0, -150.0, 450.0, rng.uniform(-90, 390)]))
    fl(P + 0xB304, rng.choice([0.0, 50.0, -250.0, 350.0, rng.uniform(-190, 290)]))
    fl(P + 0xB308, rng.choice([0.0, 100.0, -150.0, 450.0, rng.uniform(-90, 390)]))
    fl(P + 0xB304, rng.choice([0.0, 59.0, 61.0, rng.uniform(-190, 290)])) if rng.random() < 0.3 else None
    put(P + 0xB2D4, [rng.randrange(256), rng.randrange(256), rng.randrange(256)])
    for off in (0xAFD0, 0xAFE0, 0xAFE4, 0xAFE8, 0x8708, 0x870C, 0x8710, 0x8724):
        fl(P + off, rng.choice([0.0, 1.0, rng.uniform(-3, 3)]))
    for off in (0xB3D0, 0xB3CC, 0xB3C8):
        fl(P + off, rng.choice([0.0, 0.01, 1.0, 1.0 / 60, -1.0, rng.uniform(0, 3)]))
    w32(P + 0x80, S + 0x30000)
    w32(P + 0xB38C, rng.choice([0, 0, 1]))
    w16(P + 0xB390, rng.choice([0, 1, 2, 100, 160, 0xFFFF]))
    for off in (0xB3E4, 0xB3E6, 0xB3E8, 0xB3EA):
        w16(P + off, rng.choice([0, 1, 1, 2, 0xFFFF]))
    put(P + 0x8740, [rng.choice([0x45, 0x46, 0xB, 0xC, 0xD, 0xE, 0x17, 0x28, 0x48, 0, 1, 2, 3, rng.randrange(0x60)])])
    flags = rng.getrandbits(32) & ~0x00FC6EFF
    for bit in (0x2000, 0x100, 0x200, 0x400, 4, 0x800, 0x40, 0x80, 0x40000, 0x4000, 0x100000, 2, 8, 0x80000, 0x10):
        if rng.random() < (0.03 if bit == 0x2000 else 0.25):
            flags |= bit
    w32(P + 0xB3E0, flags)
    w32(P + 0x8730, rng.getrandbits(32))
    put(P + 0xB3C0, [rng.choice([0, 1, 3])])
    put(P + 0xB380, [rng.randrange(4), rng.choice([0, 0, 1]), rng.randrange(4), rng.choice([9, 9, 0, 3]), rng.randrange(4)])
    put(P + 0xB3EC, [rng.choice([0, 1, 1])])
    put(P + 0xB3ED, [rng.choice([0, 1, 2])])
    put(P + 0xB3F0, [rng.choice([0, 3, 4, 8, 9, 10])])
    put(P + 0xB3F3, [rng.choice([0x42, 1, 2])])
    put(P + 0x87AD, [rng.choice([0, 1, 2])])
    w32(P + 0xB3A4, rng.choice([0, 1]))
    w32(P + 0xB3F8, rng.choice([0, 1]))
    w32(P + 0xAFF8, rng.getrandbits(32))
    w32(P + 0x87D8, rng.choice([0, 1]))
    w16(P + 0x873C, rng.getrandbits(16))
    w32(P + 0xB3A0, O)
    for off in list(range(0xB2E8, 0xB2F4, 4)) + [0x8778, 0x877C, 0x8780]:
        fl(O + off, rng.uniform(-1, 1))
    put(O + 0xB3EC, [rng.choice([0, 1])])
    put(O + 0xB384, [rng.randrange(4)])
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
