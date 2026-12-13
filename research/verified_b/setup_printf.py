"""printf / vfprintf-select tests: a format string at S+0x100 (integer, string and some floating conversions
matching int, int, string (S+0x300), int, int, int), a random string at S+0x300, _impure_ptr -> reent S+0x4000
whose stdout (+8) is a string FILE at S+0x5000 writing into S+0x2000 (prefilled with 0xAA)."""

FMTS = [b"%d %x %s %u %c %i", b"%5d|%-8x|%.3s|%o|%#x|%+d", b"plain text", b"%d%d%s%%", b"%08X%08x%s%3c%-3c|%ld",
        b"[%*d] %s", b"%hd %hhx %s %lu %lx %li", b"%%%d%%", b"", b"%", b"abc%", b"%5.2f", b"%e", b"%Lg", b"%-10.3G",
        b"%s %E", b"\xa0%d\xff", b"%%f", b"%@f"]


def setup(rng, S):
    fmt = rng.choice(FMTS)
    s = bytes(rng.choice(b"abcXYZ019 _-") for _ in range(rng.randrange(0, 20)))
    p = [(0x802613A0 - 0x7ED4, S + 0x4000), (S + 0x4008, S + 0x5000), (S + 0x4034, 0),
         (S + 0x5000, S + 0x2000), (S + 0x5008, 0x7FFFFFFF), (S + 0x500C, 0x02080000),
         (S + 0x5010, S + 0x2000), (S + 0x5014, 0x7FFFFFFF)]

    def put(base, blob):
        blob = bytes(blob) + b"\0" + bytes(-(len(blob) + 1) % 4)
        p.extend((base + i, int.from_bytes(blob[i:i + 4], "big")) for i in range(0, len(blob), 4))

    put(S + 0x100, fmt)
    put(S + 0x300, s)
    p.extend((S + 0x2000 + i, 0xAAAAAAAA) for i in range(0, 0x100, 4))
    return p
