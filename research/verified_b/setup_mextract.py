"""money_get<char>::do_get(string&) tests. use_facet (stubbed, q-sequence) hands out moneypunct<false> S+0x200,
moneypunct<true> S+0x280 (both with vtable S+0x540, every slot on its own stub) and ctype S+0x300 (mask table
S+0x800: ' ' and '\\n' are spaces; vtable S+0x6C0 with widen slot +0x30 on a stub). The input streambuf S+0x100 has a
get record S+0x400 (cur -> S+0x900 holding a mix of ' ', '+', '-', '$', digits, avail 0..3) and a vtable S+0x5A0
whose underflow (+0x40) / uflow (+0x48) slots are stubs. Iterators at S+0x300.. are placed at S+0x320 (begin) /
S+0x328 (end); ios S+0xA00 (flags with or without showbase 0x200); err S+0x310; units string S+0x340 over S+0xD00;
sign / symbol / grouping strings returned by the facet stubs live at S+0xC00 / S+0xC40 / S+0xC80 / S+0xCC0."""


def it(rng, S):
    return [rng.choice([S + 0x100, S + 0x100, 0]),
            (rng.choice([0x20, 0x2B, 0x2D, 0x24, 0x31]) << 24) | (rng.choice([0, 1]) << 16) | (rng.choice([0, 1]) << 8)]


def setup(rng, S):
    out = []
    for f in (S + 0x200, S + 0x280):
        out += [(f + k, rng.getrandbits(32)) for k in range(0, 0x20, 4)]
        out.append((f + 0xC, S + 0x540))
    for slot, fn in ((0x10, 0x80091AEC), (0x18, 0x80091B68), (0x20, 0x80091C04), (0x28, 0x80091D44),
                     (0x30, 0x80091E94), (0x38, 0x80092298), (0x40, 0x8009245C), (0x50, 0x800915DC)):
        out += [(S + 0x540 + slot, (rng.choice([0, 4]) & 0xFFFF) << 16), (S + 0x544 + slot, fn)]
    out += [(S + 0x300 + 0xC, S + 0x6C0), (S + 0x300 + 0x14, S + 0x800),
            (S + 0x6C0 + 0x30, 0), (S + 0x6C4 + 0x30, 0x800916A8)]
    for c in range(256):
        out.append((S + 0x800 + 4 * c, 8 if c in (0x20, 0x0A) else (4 if 0x30 <= c <= 0x39 else 0)))
    out += [(S + 0x100, S + 0x400), (S + 0x1D0, S + 0x5A0),
            (S + 0x5A0 + 0x40, 0), (S + 0x5A4 + 0x40, 0x80092930), (S + 0x5A0 + 0x48, 0), (S + 0x5A4 + 0x48, 0x80092940),
            (S + 0x400, S + 0x900), (S + 0x404, rng.randrange(4)), (S + 0x414, rng.getrandbits(32))]
    data = [rng.choice([0x20, 0x2B, 0x2D, 0x24, 0x31, 0x32]) for _ in range(16)]
    out += [(S + 0x900 + k, int.from_bytes(bytes(data[k:k + 4]), "big")) for k in range(0, 16, 4)]
    b, e = it(rng, S), it(rng, S)
    out += [(S + 0x320, b[0]), (S + 0x324, b[1]), (S + 0x328, e[0]), (S + 0x32C, e[1]),
            (S + 0x310, rng.choice([0, 0, 2, 4])), (S + 0xA00, rng.choice([0, 0x200, 0x1008, 0x1208]))]
    out += [(S + 0x340, S + 0xD00), (S + 0x344, S + 0xD00 + rng.choice([0, 3])), (S + 0x34C, S + 0xD00 + rng.choice([1, 4, 0x20]))]
    for base in (0xC00, 0xC40, 0xC80, 0xCC0, 0xD00):
        sd = [rng.choice([0x2B, 0x2D, 0x24, 0x28, 0x29, 0x31]) for _ in range(16)]
        out += [(S + base + k, int.from_bytes(bytes(sd[k:k + 4]), "big")) for k in range(0, 16, 4)]
    out += [(S + 0x704, S + 0x710), (S + 0x714, rng.getrandbits(32))]
    return out
