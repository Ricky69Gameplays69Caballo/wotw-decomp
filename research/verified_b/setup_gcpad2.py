"""GameCube pad per-frame tests: pad S+0x1000 (channel +0 0..3, vtable S+0x3000 with slots +0x20 / +0x28 / +0x30 / +0x98
-> stubs, type +0xD4, connection +0xD0, stick-as-dpad flags +0xC4 / +0xC8, button map +4.., trigger map +0x40..,
axis map +0xF0.., buttons +0xCC / +0xCE, analogue bytes +0xE8.., rumble words +0xBC / +0x16C..+0x17C, +0xDC / +0xE0
near the 7 / 5 second limits); PADStatus entries 0x80246700 + c * 0xC with random sticks / triggers and error codes."""
SLOTS = {0x20: 0x800AE250, 0x28: 0x800B269C, 0x30: 0x800B26C4, 0x98: 0x800B6D8C}


def setup(rng, S):
    p = S + 0x1000
    out = [(p, rng.randrange(4)), (p + 0xE4, S + 0x3000), (p + 0xD4, rng.choice([0, 8, 2, 4, 1])),
           (p + 0xD0, rng.choice([0, 1, 2, 2])), (p + 0xC4, rng.choice([0, 1])), (p + 0xC8, rng.choice([0, 0, 1])),
           (p + 0xCC, rng.randrange(1 << 32)), (p + 0xE8, rng.randrange(1 << 32)), (p + 0xEC, rng.randrange(1 << 32)),
           (p + 0xBC, rng.choice([0, 1])), (p + 0x16C, rng.choice([0, 1, 2, 5, 100])), (p + 0x170, rng.randrange(3)),
           (p + 0x174, rng.randrange(4)), (p + 0x178, rng.choice([0, 1])),
           (p + 0x17C, rng.choice([0, 0, 1, 50, 127, 0xFF]) << 24),
           (p + 0xDC, rng.choice([0, 1, 419, 420, 421, 1000])), (p + 0xE0, rng.choice([0, 299, 300, 301]))]
    for slot, fn in SLOTS.items():
        out += [(S + 0x3000 + slot, rng.choice([0, 4]) << 16), (S + 0x3004 + slot, fn)]
    for i in range(0, 0x3C, 4):
        out.append((p + 4 + i, rng.randrange(1 << 32)))
    for i in range(30):
        out += [(p + 0x40 + 4 * i, rng.choice([0xFFFFFFFF, 0, 1, 0xFFFFFFFF])),
                (p + 0xF0 + 4 * i, rng.choice([0xFFFFFFFF, 0, 1, 2, 3, 5, 0xFFFFFFFE]))]
    for c in range(4):
        e = 0x80246700 + c * 0xC
        out += [(e, rng.randrange(1 << 32)), (e + 4, rng.randrange(1 << 32)),
                (e + 8, (rng.randrange(1 << 16) << 16) | (rng.choice([0, 0xFF, 0xFE, 0xFD, 1]) << 8))]
    return out
