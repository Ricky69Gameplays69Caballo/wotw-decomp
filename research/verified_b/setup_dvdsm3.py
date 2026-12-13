"""dvd.c stateReady / stateBusy / cbForStateBusy tests: block S+0x100 (command 0..15, state, offset, length,
address, transferred +0x20 equal to the length or not, current transfer +0x1C, callback null or the stub
0x800AE250), executing 0x80259AC0 -> the block, pause / pausing / fatal / canceling flags, cancel callback,
resume-from-here 0..8, current command 0..15, auto-finishing, the optional command hook 0x80259570 and the extra
read command 0x8025957C (stubs / values), the DI length and immediate registers, the bus clock and the stored error
0x80259AEC. args draws interrupt reasons."""


def args(rng):
    return rng.choice([0x10, 1, 2, 8, 9, 3, 0, 4])


def setup(rng, S):
    b = S + 0x100
    cmd = rng.randrange(16)
    length = rng.choice([0, 0x20, 0x80000, 0x100000, 0x123])
    return [(b + 8, cmd), (b + 0xC, rng.randrange(12)), (b + 0x10, rng.getrandbits(32)), (b + 0x14, length),
            (b + 0x18, rng.getrandbits(32)), (b + 0x1C, rng.choice([0, 1, 0x20, 0x80000])),
            (b + 0x20, rng.choice([length, 0, 0x20, length - 0x20 if length >= 0x20 else 0])),
            (b + 0x28, rng.choice([0, 0x800AE250])), (0x80259AC0, b),
            (0x80259ACC, rng.choice([0, 0, 0, 1])), (0x80259AD0, 0), (0x80259AD8, rng.choice([0, 0, 0, 1])),
            (0x80259AE0, rng.choice([0, 0, 1])), (0x80259AE4, rng.choice([0, 0x800AE250])),
            (0x80259AE8, rng.choice([0, 0, 0, 1, 2, 3, 4, 5, 6, 7, 8, 0xFFFFFFFF])), (0x80259ADC, rng.choice([cmd, rng.randrange(16), 0x10, 0x11, 0xffffffff,0xffffffff,0xffffffff])),
            (0x80259AD4, rng.choice([0, 1])), (0x80259570, 0x800C6D64), (0x8025957C, rng.choice([0x10, 0x11])),
            (0x80259AEC, rng.getrandbits(32)), (0xCC006018, rng.choice([0, 0x10, 0x20])),
            (0xCC006020, rng.getrandbits(32)), (0x800000F8, 0x09A7EC80)]
