"""Debug print tests: enable word 0x80259748 (small data), a format string at S+0x100 using int, string (S+0x300),
int, int and a random string at S+0x300; _impure_ptr -> S+0x4000 with a null locale pointer for vsprintf."""

FMTS = [b"%d %s %x %u", b"voice %3d", b"plain", b"%-6d|%-6s|%o", b"", b"%%%d%%"]


def setup(rng, S):
    p = [(0x802613A0 - 0x7C58, rng.choice([0, 1, 1])), (0x802613A0 - 0x7ED4, S + 0x4000), (S + 0x4034, 0)]

    def put(base, blob):
        blob = bytes(blob) + b"\0" + bytes(-(len(blob) + 1) % 4)
        p.extend((base + i, int.from_bytes(blob[i:i + 4], "big")) for i in range(0, len(blob), 4))

    put(S + 0x100, rng.choice(FMTS))
    put(S + 0x300, bytes(rng.choice(b"abcXYZ019 ") for _ in range(rng.randrange(0, 12))))
    return p
