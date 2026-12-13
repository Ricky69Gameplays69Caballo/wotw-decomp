"""strftime-style formatter tests: a time facet at S+0x400 whose 45 SGI strings point at short names in S+0x1000..
(format strings for X / x / c and their alternates use only leaf conversions), a tm at S+0x300 (fields in and slightly
out of range), the output buffer S+0xC00 and a format copy for %D / %R / %r / %T at S+0x1400; args(): the conversion
character."""

FORMATS = {0x280: b"%H:%M:%S", 0x290: b"%m/%d/%y", 0x2B0: b"%#d.%b", 0x2A0: b"%a %b %e %H:%M:%S %Y", 0x2C0: b"%A %#d %B"}


def setup(rng, S):
    out = []
    data = bytearray(0x400)
    for i in range(0x2D0 // 16):
        off = 16 * i
        b = 0x10 * i
        text = FORMATS.get(off)
        if text is None:
            text = bytes(rng.choice(b"AbCdEfGh") for _ in range(rng.choice([0, 1, 3, 5])))
        text = text[:0x3F]
        if off in FORMATS:
            b = 0x300 + (list(FORMATS).index(off)) * 0x20
        data[b:b + len(text)] = text
        out += [(S + 0x400 + off, S + 0x1000 + b), (S + 0x404 + off, S + 0x1000 + b + len(text)),
                (S + 0x40C + off, S + 0x1000 + b + 0x20)]
    out += [(S + 0x1000 + k, int.from_bytes(bytes(data[k:k + 4]), "big")) for k in range(0, 0x400, 4)]
    fmt = rng.choice([b"%H%M%S %p ab", b"%m%d%y %I x", b"%#dZ%%%b   %e"]) + bytes(0x20)
    out += [(S + 0x1400 + k, int.from_bytes(fmt[k:k + 4], "big")) for k in range(0, 0x20, 4)]
    tm = [rng.randrange(0, 61), rng.randrange(0, 60), rng.choice([0, 9, 11, 12, 13, 23, rng.randrange(24)]),
          rng.choice([1, 9, 10, 31, rng.randrange(1, 32)]), rng.randrange(12), rng.choice([-1900, 0, 99, 100, 104, 70, rng.randrange(-50, 200)]),
          rng.randrange(7), rng.choice([0, 1, 3, 6, 360, 364, 365, rng.randrange(366)]), rng.choice([-1, 0, 1])]
    out += [(S + 0x300 + 4 * k, v & 0xFFFFFFFF) for k, v in enumerate(tm)]
    out += [(S + 0xC00 + k, 0) for k in range(0, 0x200, 4)]
    out += [(S + 0x704, S + 0x710), (S + 0x714, rng.getrandbits(32))]
    return out


def args(rng):
    return ord(rng.choice("aAbBcCdeHIjmMSklnt%pDRrTuUwWxXyYsgGzhVQ"))
