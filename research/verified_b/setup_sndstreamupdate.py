"""Stream update tests: stream state 0x80204970 with open / filled / started / paused / resume flags (+4, +8, +0xC,
+0x10, +0x20, +0x24), buffer slots +0x14.. (0 or busy) with current slot +0xD0 (0..1), queued count +0xCC, voices
+0xB4 / +0xB8 -> S+0x100 / S+0x200 (hardware voice +4), ARAM areas +0xC4 / +0xC8 and buffer size +0xE4."""


def setup(rng, S):
    B = 0x80204970
    p = [(B + 4, rng.choice([0, 1, 1, 1])), (B + 8, rng.choice([0, 1])), (B + 0xC, rng.choice([0, 1])),
         (B + 0x10, rng.choice([0, 0, 1])), (B + 0x20, rng.choice([0, 0, 1])), (B + 0x24, rng.choice([0, 1])),
         (B + 0x14, rng.choice([0, 1])), (B + 0x18, rng.choice([0, 1])), (B + 0xD0, rng.randrange(2)),
         (B + 0xCC, rng.choice([0, 1, 3])), (B + 0xB4, S + 0x100), (B + 0xB8, S + 0x200), (S + 0x104, 0x11), (S + 0x204, 0x22),
         (B + 0xC4, rng.randrange(1 << 24)), (B + 0xC8, rng.randrange(1 << 24)), (B + 0xE4, rng.randrange(1 << 16))]
    return p
