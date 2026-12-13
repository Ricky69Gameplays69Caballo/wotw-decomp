"""VI tests: the VI registers 0xCC002000..0xCC00207F random (display interrupt registers with the pending bit 0x8000
set or clear), the retrace state (count, changed flag, change mode 0 / 1, pre / post / position callbacks null or
stubs, the 64-bit shadow-changed mask with a few bits set), the shadow block 0x801EF5D8 (registers +0x78.., timing /
tv-mode words), and args = TV modes (valid ones from the timing table, some invalid)."""


def args(rng):
    return rng.choice([0, 1, 2, 3, 4, 5, 8, 9, 16, 17, 20, 21, 24, 26, 6, 27, 100])


def setup(rng, S):
    out = [(0xCC002000 + off, rng.getrandbits(32)) for off in range(0, 0x80, 4)]
    for off in (0x30, 0x34, 0x38, 0x3C):
        out.append((0xCC002000 + off, (rng.choice([0, 0x8000]) | rng.getrandbits(15)) << 16 | rng.getrandbits(16)))
    hi = 0
    lo = 0
    for _ in range(rng.choice([0, 1, 3, 5])):
        n = rng.randrange(0x3B)
        if n < 32:
            hi |= 1 << (31 - n)
        else:
            lo |= 1 << (63 - n)
    out += [(0x80259B7C, rng.getrandbits(16)), (0x80259B80, rng.choice([0, 1, 1])), (0x80259BB0, rng.choice([0, 1])),
            (0x80259B8C, rng.choice([0, 0x800AE250])), (0x80259B90, rng.choice([0, 0x800C6D64])),
            (0x80259B94, rng.choice([0, 0x800C0D28])), (0x80259BB8, hi), (0x80259BBC, lo),
            (0x80259BC8, rng.getrandbits(32))]
    for off in range(0x78, 0x100, 4):
        out.append((0x801EF5D8 + off, rng.getrandbits(32)))
    out += [(0x801EF5D8 + 0x144, rng.getrandbits(32)), (0x801EF5D8 + 0x118, rng.getrandbits(32))]
    return out
