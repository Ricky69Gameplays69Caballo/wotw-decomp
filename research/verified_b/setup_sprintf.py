"""sprintf tests: a format string at S+0x100 (integer / char / string conversions matching the argument layout
int, int, string (S+0x300), int, int, int) and a random string at S+0x300; output buffer at S+0x2000 prefilled with 0xAA."""

FMTS = [b"%d %x %s %u %c %i", b"%5d|%-8x|%.3s|%o|%#x|%+d", b"plain text", b"%d%d%s%%", b"%08X%08x%s%3c%-3c|%ld",
        b"[%*d] %s", b"%hd %hhx %s %lu %lx %li", b"%%%d%%", b""]


def setup(rng, S):
    fmt = rng.choice(FMTS)
    s = bytes(rng.choice(b"abcXYZ019 _-") for _ in range(rng.randrange(0, 20)))
    p = []

    def put(base, blob):
        blob = bytes(blob) + b"\0" + bytes(-(len(blob) + 1) % 4)
        p.extend((base + i, int.from_bytes(blob[i:i + 4], "big")) for i in range(0, len(blob), 4))

    put(S + 0x100, fmt)
    put(S + 0x300, s)
    p.extend((S + 0x2000 + i, 0xAAAAAAAA) for i in range(0, 0x100, 4))
    return p
