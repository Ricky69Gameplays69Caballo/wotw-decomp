"""MIXUpdateSettings tests: all 64 channels get random state (about 2/3 with a voice PB in scratch, random pending-flag bits in
the mode word, dB settings, current / target volumes), random sound mode, aux-return index and target (0..20 range)."""


def setup(rng, S):
    p = [(0x80259EA0, rng.choice([0, 1, 2, 3, 4])),
         (0x80259E98, rng.randrange(0, 20)), (0x80259E9C, rng.randrange(0, 20))]
    for k in range(64):
        c = 0x80243580 + k * 0x60
        vpb = 0 if rng.random() < 0.33 else S + 0x1000 + k * 0x200
        p.append((c, vpb))
        p.append((c + 4, (rng.getrandbits(4) << 28) | rng.getrandbits(3)))
        for off in range(8, 0x38, 4):
            p.append((c + off, rng.choice([0, rng.randint(-960, 0), rng.randint(-300, 60), -904, 60, -30]) & 0xFFFFFFFF))
        for off in range(0x38, 0x60, 4):
            p.append((c + off, rng.choice([rng.getrandbits(32), 0, (rng.getrandbits(16) << 16) | 0xFF64, rng.getrandbits(16)])))
        if vpb:
            p.append((vpb + 0x1C, rng.getrandbits(32)))
    return p
