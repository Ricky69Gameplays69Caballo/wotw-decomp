"""money_get / num_get-style tests: a facet at S+0x200 (vtable at +0xC -> S+0x540, extractor slot +0x18 on stub
0x80091C04), a streambuf at S+0x100 (get record S+0x400 with cur S+0x900 and avail -1 / 0 / 2, vtable +0xD0 ->
S+0x5A0 with the underflow slot +0x40 on stub 0x80091AEC), istreambuf_iterators at S+0x300 (begin) / S+0x308 (end)
whose streambuf is null or S+0x100 and whose cache flags vary, an error word at S+0x310 (0 / 2 / 4 / 6), the result
slot at S+0x320, EH context S+0x700."""


def it(rng, S):
    return [rng.choice([0, S + 0x100]),
            (rng.choice([0x41, 0x30, 0xFF]) << 24) | (rng.choice([0, 1]) << 16) | (rng.choice([0, 1]) << 8)]


def setup(rng, S):
    out = [(S + 0x200 + k, rng.getrandbits(32)) for k in range(0, 0x40, 4)]
    out += [(S + 0x20C, S + 0x540), (S + 0x558, (rng.choice([0, 4]) & 0xFFFF) << 16), (S + 0x55C, 0x80091C04)]
    out += [(S + 0x100, S + 0x400), (S + 0x1D0, S + 0x5A0), (S + 0x5E0, (rng.choice([0, 4]) & 0xFFFF) << 16),
            (S + 0x5E4, 0x80091AEC), (S + 0x400, S + 0x900), (S + 0x404, rng.choice([0xFFFFFFFF, 0, 2]))]
    b, e = it(rng, S), it(rng, S)
    out += [(S + 0x300, b[0]), (S + 0x304, b[1]), (S + 0x308, e[0]), (S + 0x30C, e[1]),
            (S + 0x310, rng.choice([0, 2, 4, 6])), (S + 0x900, rng.getrandbits(32))]
    out += [(S + 0xC00 + k, rng.getrandbits(32)) for k in range(0, 0x20, 4)]
    out += [(S + 0x704, S + 0x710), (S + 0x714, rng.getrandbits(32))]
    return out
