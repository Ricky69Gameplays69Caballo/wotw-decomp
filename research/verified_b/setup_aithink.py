"""CPU AI decision tests (0x8004AFAC): AI state S+0x100 (own player +0x64 = S+0x10000, target link +0x68 -> S+0x8200
-> S+0x20000 or null (then the grabber word +0x87B8), move data +0x60 -> S+0x8500, timers / cooldowns / flags at
their edges, personality bytes +0x2E0..+0x2F2, zone counters +0xB0); output vector S+0x8000, action words S+0x8100;
players near each other, far apart, at a fixed spot (1, 2, 3) the path stub can return, or on the two waypoint routes
(0x801825BC / 0x8018261C); carried object 0..3 / 0x63 / 0xC7, command word +0x873C, animations; MGR = 0x80400000
(front end flags and arena, scenery S+0x30000 with four objects and type data S+0x5C000, helper object +0x2D880 ->
S+0x8300 (vtable slot +0x50 -> stub 0x800AE250) or null, zones +0x4B8 -> S+0x8800, team slots +0x2D540). Fields
are collected byte by byte so neighbouring halfwords and bytes never overwrite each other."""
import struct

T = [0.0, 0.0, -1.0, 1.0, 0.5, 2.0, 0.01, 11.99, 100.0, 300.0]
ROUTE1 = [(140.0, 100.0), (128.28, 128.28), (100.0, 140.0), (71.72, 128.28), (60.0, 100.0), (71.72, 71.72), (100.0, 60.0), (128.28, 71.72)]
ROUTE2 = [(125.0, 140.0), (117.68, 157.68), (100.0, 165.0), (82.32, 157.68), (75.0, 140.0), (82.32, 122.32), (100.0, 115.0), (117.68, 122.32)]


def setup(rng, S):
    s, Me, Tg, E, Z, M = S + 0x100, S + 0x10000, S + 0x20000, S + 0x30000, S + 0x8800, 0x80400000
    mem = {}

    def put(addr, data):
        for i, b in enumerate(data):
            mem[addr + i] = b

    def w32(addr, v):
        put(addr, (v & 0xFFFFFFFF).to_bytes(4, "big"))

    def w16(addr, v):
        put(addr, (v & 0xFFFF).to_bytes(2, "big"))

    def w8(addr, v):
        mem[addr] = v & 0xFF

    def fl(addr, v):
        put(addr, struct.pack(">f", v))

    w32(s + 0x64, Me); w32(s + 0x68, S + 0x8200); w32(S + 0x8200, rng.choice([Tg, Tg, Tg, 0]))
    w32(Me + 0x87B8, rng.choice([Tg, 0])); w32(s + 0x60, S + 0x8500); w32(S + 0x8500, rng.choice([0, 1, 2, 3]))
    w32(0x801A5B44, M); w32(M + 0x518, 0x80410000); w8(0x804105BD, rng.randrange(8)); w32(0x804105CC, rng.choice([0, 1]))
    w32(M + 0x2D87C, E); w32(M + 0x2D880, rng.choice([S + 0x8300, 0])); w32(S + 0x8300, S + 0x8400)
    w16(S + 0x8450, rng.choice([0, 4])); w32(S + 0x8454, 0x800AE250); w32(M + 0x4B8, Z)
    w8(Z + 0x7CC, rng.randrange(4))
    fl(Z + 0x7C0, rng.choice([-9999.0, 0.0, 50.0, 90.0, rng.uniform(-10, 10)])); fl(Z + 0x7C4, 0.0)
    fl(Z + 0x7C8, rng.uniform(-10, 10))
    for k in range(4):
        w32(M + 0x2D540 + k * 0x38, Me)
    spread = rng.choice([6.0, 6.0, 40.0, 80.0])
    w8(s + 0x130, rng.randrange(9)); w8(s + 0x131, rng.randrange(9))
    for pl in (Me, Tg):
        for j in range(3):
            fl(pl + 0xB300 + 4 * j, rng.uniform(-spread, spread)); fl(pl + 0xB2F4 + 4 * j, rng.uniform(-6, 6))
        w8(pl + 0xB36C, rng.choice([0, 2, 1])); w16(pl + 0x873C, rng.randrange(1 << 16))
        w8(pl + 0x87AC, rng.choice([0, 3, 7])); w8(pl + 0x87AD, rng.choice([0, 1, 2]))
        w8(pl + 0x87AE, rng.choice([0, 1, 2, 3, 0x63, 0x63, 0xC7])); w8(pl + 0x87AF, rng.choice([7, 0, 7]))
        w8(pl + 0x8740, rng.choice([0x16, 0x10, 0x11, 0x3B, 0x32, 0x3A, 7, 8, 0xC, 0x48, 0x2F, 0x38, 0x39, rng.randrange(0x4B)]))
        w32(pl + 0xB3E0, rng.choice([0, 0x40000])); fl(pl + 0xAFD0, rng.uniform(0.5, 3))
        w32(pl + 0x87D8, rng.choice([0, 0, 1])); fl(pl + 0x87D4, rng.choice([0.5, 1.0, 5.0, 20.0, 100.0]))
        fl(pl + 0x87E0, rng.choice([0.5, 5.0, 20.0, 30.0])); fl(pl + 0x87C8, rng.choice([0.0, 50.0, 120.0]))
        w8(pl + 0xB380, rng.randrange(4)); w8(pl + 0xB383, rng.choice([1, 8, 2]))
        w8(pl + 0xB392, rng.choice([0, 1, 2])); w32(pl + 0xB394, rng.choice([0, Tg, Me]))
        fl(pl + 0xB2E8, rng.uniform(-1, 1)); fl(pl + 0xB2F0, rng.uniform(-1, 1))
        w32(pl + 0x8738, rng.choice([0, 0x10])); w8(pl + 0xB3EC, rng.choice([0, 1]))
    spot = rng.random()
    if spot < 0.15:
        put(Tg + 0xB300, struct.pack(">fff", 1.0, 2.0, 3.0))
    elif spot < 0.3:
        x, z = ROUTE1[mem[s + 0x130] % 8]
        put(Me + 0xB300, struct.pack(">fff", x + rng.uniform(-3, 3), 0.0, z + rng.uniform(-3, 3)))
    elif spot < 0.45:
        x, z = ROUTE2[mem[s + 0x131] % 8]
        put(Me + 0xB300, struct.pack(">fff", x + rng.uniform(-3, 3), 0.0, z + rng.uniform(-3, 3)))
    for i in range(4):
        o = E + 0x22AC + i * 0x1BB0
        td = S + 0x5C000 + i * 0x100
        w32(o + 0x1B94, td); w8(td + 0x7B, rng.randrange(8)); w8(td + 0x85, rng.choice([0, 2, 6]))
        for j in range(3):
            fl(o + 0x1B6C + 4 * j, rng.uniform(-8, 8))
    for b in range(3):
        box = Z + b * 0x7C
        lo = [rng.uniform(-12, 0) for _ in range(3)]
        for j in range(3):
            fl(box + 4 * j, lo[j]); fl(box + 0xC + 4 * j, lo[j] + rng.uniform(4, 20)); fl(box + 0x18 + 4 * j, rng.uniform(-8, 8))
        w8(box + 0x78, rng.randrange(9))
    for off in (0xC, 0x10, 0x14, 0x1C, 0x20, 0x34, 0x3C, 0x44, 0x144, 0x14C, 0x150, 0x154, 0x2C4, 0x2C8, 0x2CC,
                0x2D4, 0x2D8, 0x2F8, 0x2FC):
        fl(s + off, rng.choice(T))
    for off in (0x2C, 0x30, 0x38, 0x9C, 0xA4, 0x134, 0x13C, 0x140, 0x148, 0x2DC, 0x300, 0x308, 0x30C):
        w32(s + off, rng.choice([0, 0, 1, 2]))
    for off in (0x18, 0x48, 0x4A, 0x58, 0x5C, 0x13A, 0x2F4):
        w16(s + off, rng.choice([0, 1, 2, 0xFFFF, 5]))
    w16(s + 0x132, rng.choice([0, 1, 10, 0xFFFF]))
    w8(s + 0x40, rng.choice([0, 0, 1, 2])); w8(s + 0x41, rng.choice([0, 0, 1, 2])); w8(s + 0x5A, rng.choice([0, 1]))
    w8(s + 0x138, rng.choice([0, 1, 0xFF]))
    for off in range(0x2E0, 0x2F3):
        w8(s + off, rng.choice([0, 10, 25, 50, 75, 95, 100, 0x80]))
    for off in range(0xB0, 0xC8):
        w8(s + off, rng.choice([0, 1, 5]))
    words = {}
    for addr, b in mem.items():
        words.setdefault(addr & ~3, {})[addr & 3] = b
    out = []
    for wa, parts in words.items():
        if len(parts) == 4:
            out.append((wa, int.from_bytes(bytes(parts[i] for i in range(4)), "big")))
        else:
            base = list(rng.randbytes(4))
            for i, b in parts.items():
                base[i] = b
            out.append((wa, int.from_bytes(bytes(base), "big")))
    return out
