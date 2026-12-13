"""dvd.c API tests: the command block S+0x100 (command 0..15, state -1..11, callback null or the stub 0x800AE250),
the executing block 0x80259AC0 (null, the dummy block 0x801EF420 or S+0x100), pause / pausing / fatal / canceling
flags, the cancel callback, resume-from-here, auto-invalidation, the DI cover register, and the dummy block state."""


def setup(rng, S):
    b = S + 0x100
    return [(b + 8, rng.choice([1, 4, 5, 0xD, 0xE, 0xF, 6, 2, rng.randrange(16)])),
            (b + 0xC, rng.choice([0xFFFFFFFF, 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11])),
            (b + 0x14, rng.getrandbits(16)), (b + 0x18, rng.getrandbits(32)),
            (b + 0x28, rng.choice([0, 0x800AE250])),
            (0x80259AC0, rng.choice([0, 0x801EF420, b, b])), (0x80259ACC, rng.choice([0, 0, 1])),
            (0x80259AD0, rng.choice([0, 0, 1])), (0x80259AD8, rng.choice([0, 0, 0, 1])),
            (0x80259AE0, rng.choice([0, 1])), (0x80259AE4, rng.getrandbits(32)), (0x80259AE8, rng.choice([0, 0, 3])),
            (0x8025956C, rng.choice([0, 1])), (0xCC006004, rng.getrandbits(3)), (0x801EF42C, rng.randrange(12))]


def args(rng):
    return rng.choice([0, 0x800AE250])
