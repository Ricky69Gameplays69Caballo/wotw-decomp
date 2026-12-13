"""Controller manager tests: manager S+0x100 (pad array S+0x200 -> pads S+0x1000 + i * 0x200, pad count 0..4); every
pad (and the four static pads 0x80192E40 + k * 0x180) has vtable S+0x3000 whose slots +0x08 / +0x10 / +0x38 / +0x40 /
+0x48 / +0x50 / +0x60 / +0x68 / +0x70 / +0x90 point at distinct stubs with random this-adjusts; flag word +0xD4,
connected word +0xD0, current / previous buttons +0xCC / +0xCE."""
SLOTS = {0x08: 0x800AE250, 0x10: 0x800B269C, 0x38: 0x800B26C4, 0x40: 0x800B6D8C, 0x48: 0x800BF4C4,
         0x50: 0x800C6D64, 0x60: 0x800C0D28, 0x68: 0x800C0D58, 0x70: 0x800C2310, 0x90: 0x800C4470}


def setup(rng, S):
    m = S + 0x100
    p = [(m, S + 0x200), (m + 8, rng.choice([0, 1, 2, 3, 4, 4]))]
    for slot, fn in SLOTS.items():
        p += [(S + 0x3000 + slot, rng.choice([0, 4, 0xFFFC]) << 16), (S + 0x3004 + slot, fn)]
    pads = [S + 0x1000 + i * 0x200 for i in range(4)] + [0x80192E40 + k * 0x180 for k in range(4)]
    for i in range(4):
        p.append((S + 0x200 + 4 * i, pads[i]))
    for pad in pads:
        p += [(pad + 0xE4, S + 0x3000), (pad + 0xD4, rng.choice([0, 1, 2, 3, 0x10])), (pad + 0xD0, rng.choice([0, 1])),
              (pad + 0xCC, rng.randrange(1 << 32))]
    return p
