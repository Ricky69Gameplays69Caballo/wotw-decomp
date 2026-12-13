"""Stream control tests: sound-up flag 0x80259730, running flag 0x80259760, stream state 0x80204970 (paused-before
+0x10, paused-latched +0x20, pause flag +0x24, voices +0xB4 / +0xB8 -> S+0x100 / S+0x200 or none, each with a
hardware voice word +4 or 0)."""


def setup(rng, S):
    return [(0x80259730, rng.choice([0, 1, 1, 1])), (0x80259760, rng.choice([0, 1, 1])),
            (0x80204980, rng.choice([0, 1])), (0x80204990, rng.choice([0, 1])), (0x80204994, rng.choice([0, 1])),
            (0x80204A24, rng.choice([S + 0x100, 0])), (0x80204A28, rng.choice([S + 0x200, 0])),
            (S + 0x104, rng.choice([0, 0x55])), (S + 0x204, rng.choice([0, 0x66]))]
