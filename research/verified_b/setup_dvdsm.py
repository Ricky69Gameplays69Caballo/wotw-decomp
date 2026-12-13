"""dvd.c state-machine tests: the executing block 0x80259AC0 -> S+0x100 (command, state, offset, length, address,
disk-ID pointer +0x24 -> S+0x300, callback null or the stub 0x800AE250), the DI registers with drive error words
(DIIMMBUF 0xCC006020: the special codes 0x20400 / 0x62800 / 0x23A00 / 0xB5A01 / 0x31100 with status bytes 0..4, or
random), boot info 0x80259AC8 -> S+0x200 (magic +0x20, FST address / size +0x38 / +0x3C), the temporary buffer
0x801EF3E0 (offset / length, disk ID at +0x20 equal to or different from the expected one at S+0x300 and the current
ID 0x80259AC4 -> S+0x340), current command, canceling / cancel callback, retry counter and last error, last state
(a stub) and the initialised flag."""

CODES = [0x20400, 0x62800, 0x23A00, 0xB5A01, 0x31100, 0x30200]


def setup(rng, S):
    b = S + 0x100
    err = rng.choice(CODES + [rng.getrandbits(24)]) | (rng.choice([0, 1, 2, 3, 4]) << 24)
    out = [(0x80259AC0, b), (b + 8, rng.choice([1, 3, 4, 5, 0xD, 0xF, 2, 6])), (b + 0xC, rng.randrange(12)),
           (b + 0x10, rng.getrandbits(32)), (b + 0x14, rng.getrandbits(16)), (b + 0x18, rng.getrandbits(32)),
           (b + 0x24, S + 0x300), (b + 0x28, rng.choice([0, 0x800AE250])),
           (0xCC006020, err), (0x80259AC8, S + 0x200),
           (S + 0x220, rng.choice([0xE5207C22, 0x0D15EA5E, 0x12345678])), (S + 0x238, rng.getrandbits(32)),
           (S + 0x23C, rng.choice([0x100, 0x2000, 0x40])), (0x801EF3E4, rng.getrandbits(32)),
           (0x801EF3E8, rng.choice([0x40, 0x1000, 0x3000])), (0x80259AC4, S + 0x340),
           (0x80259ADC, rng.choice([3, 3, 4, 5, 0xD, 0xF, 1, 2, 0xE])), (0x80259AE0, rng.choice([0, 0, 1])),
           (0x80259AE4, rng.choice([0, 0x800AE250])), (0x80259AF4, rng.choice([0, 1, 2])),
           (0x80259AF0, rng.choice([err & 0xFFFFFF, 0, 0x31100])), (0x80259B14, 0x800C6D64), (0x80000020, rng.choice([0xE5207C22, 0x0D15EA5E, 0x12345678])),
           (0x80259B08, rng.choice([0, 0, 1])), (0x80259568, 0x80180000)]
    idw = [rng.getrandbits(32) for _ in range(8)]
    other = list(idw) if rng.random() < 0.5 else [rng.getrandbits(32) for _ in range(8)]
    for k in range(8):
        out += [(0x801EF400 + 4 * k, idw[k]), (S + 0x300 + 4 * k, other[k]), (S + 0x340 + 4 * k, rng.choice([idw[k], other[k]]))]
    return out


def args(rng):
    """Interrupt reasons (0x10 timeout, 1 transfer done, 2 error, 4 cover, combinations) or drive error words."""
    return rng.choice([0x10, 1, 2, 3, 4, 0, 0x20400, 0x62800, 0x23A00, 0xB5A01, 0x31100, 0x1031100, 0x2023A00,
                       rng.getrandbits(32)])
