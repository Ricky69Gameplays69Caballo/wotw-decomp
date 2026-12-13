"""Card save screen tests (0x8001BFD8, same layout as the card check screen, states 0..0x13, flags 0x801A5B3C / 40): screen S+0x100 (vtable +0x1C -> S+0x40000: add +0x38 -> stub 0x800AE250, previous +0x40
-> 0x800B269C, next +0x48 -> 0x800B26C4, focus +0x50 -> 0x800B6D8C; current widget +0 one of the buttons; card slot
+0x20 -> S+0x2000 (ready byte +3, result word +0x30); state +0x28 0..0x11 or -1; frame counter +0x2C near 1x / 2x
/ 4x the 60 fps rate; remembered-screen flag +0x53C); save flags 0x801A5B2C / 0x801A5B30; MGR = S+0x10000 (front end
S+0x18000); pads +0x24 are real data as in setup_feteamselect.py (button queries run the original 0x800066C8)."""


def setup(rng, S):
    s, M, P = S + 0x100, S + 0x10000, S + 0x30000
    p = [(0x801A5B44, M), (M + 0x518, S + 0x18000), (s + 0x24, P), (P, S + 0x30100),
         (S + 0x33040, 0), (S + 0x33044, 0x800066C8), (s + 0x1C, S + 0x40000),
         (s, s + rng.choice([0x4A8, 0x418, 0x2F8, 0x268, 0x388, 0x34])),
         (s + 0x20, S + 0x2000), (S + 0x2000, rng.choice([0xFF, 0xFF, 0xFF, 0x00, 0x12])),
         (S + 0x2030, rng.choice([0, 5, 0xFFFFFFFF, 0x80000000])),
         (s + 0x28, rng.choice(list(range(0x14)) + [0x14, 0xFFFFFFFF])),
         (s + 0x2C, rng.choice([0, 58, 59, 60, 118, 119, 120, 238, 239, 240, rng.randrange(300)])),
         (s + 0x30, rng.choice([0xE9, 0x101, 0xF3]) << 16), (s + 0x53C, rng.choice([0, 1])),
         (0x801A5B3C, rng.choice([0, 1])), (0x801A5B40, rng.choice([0, 1]))]
    for slot, fn in ((0x38, 0x800AE250), (0x40, 0x800B269C), (0x48, 0x800B26C4), (0x50, 0x800B6D8C)):
        p += [(S + 0x40000 + slot, rng.choice([0, 4, 0xFFFC]) << 16), (S + 0x40000 + slot + 4, fn)]
    press = rng.choice([0.15, 0.3, 0.6])
    for pad in range(4):
        q = S + 0x31000 + pad * 0x200
        t = S + 0x32000 + pad * 0x100
        p += [(S + 0x30100 + 4 * pad, q), (q, t), (q + 0xE4, S + 0x33000)]
        for btn in range(8):
            e = S + 0x34000 + (pad * 8 + btn) * 0x100
            p += [(t + 4 * btn, e), (e + 0xD0, 1 if rng.random() < press else 0)]
    return p
