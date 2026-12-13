"""Team select update tests: screen S+0x100 (page byte +0x46D2, ready words +0x46C8, layout bytes +0x46D0, player
states +0x23E0..+0x23EC from {0, 1, 3, 4, 2}); MGR = S+0x10000 (pads +0x4FC -> S+0x30000, front end +0x518 ->
S+0x18000 with handicap bytes +0x564 / +0x565 per page near 0 and 5). The pad manager is real data: pad p's object
S+0x31000 + p * 0x200 (connected word +0xD0, vtable +0xE4 -> S+0x33000 whose button query slot +0x40 runs the
original 0x800066C8 on a per-pad table S+0x32000 + p * 0x100 of per-button records with a pressed word at +0xD0),
so every (pad, button) query has its own random answer."""


def setup(rng, S):
    s, M, P = S + 0x100, S + 0x10000, S + 0x30000
    pg = rng.choice([0, 1])
    p = [(0x801A5B44, M), (M + 0x4FC, P), (M + 0x518, S + 0x18000), (P, S + 0x30100),
         (S + 0x33040, 0), (S + 0x33044, 0x800066C8),
         (s + 0x46D0, (rng.choice([0, 1]) << 24) | (rng.choice([0, 1]) << 16) | (pg << 8)),
         (s + 0x46C8, rng.choice([0, 0, 1])), (s + 0x46CC, rng.choice([0, 0, 1]))]
    for k in range(4):
        p.append((s + 0x23E0 + 4 * k, rng.choice([0, 1, 1, 3, 4, 2, 0xFFFFFFFF])))
    hb = {}
    for g in range(2):
        h = S + 0x18000 + 0x564 + g * 0x17
        hb[h] = rng.choice([0, 1, 4, 5, 6])
        hb[h + 1] = rng.randrange(256)
    words = {}
    for addr, v in hb.items():
        w = addr & ~3
        words.setdefault(w, list(rng.randbytes(4)))[addr - w] = v
    p += [(w, int.from_bytes(bytes(b), "big")) for w, b in words.items()]
    press = rng.choice([0.15, 0.3, 0.5])
    for pad in range(2):
        q = S + 0x31000 + pad * 0x200
        t = S + 0x32000 + pad * 0x100
        p += [(S + 0x30100 + 4 * pad, q), (q, t), (q + 0xD0, rng.choice([0, 1, 1])), (q + 0xE4, S + 0x33000)]
        for btn in range(8):
            e = S + 0x34000 + (pad * 8 + btn) * 0x100
            p += [(t + 4 * btn, e), (e + 0xD0, 1 if rng.random() < press else 0)]
    return p
