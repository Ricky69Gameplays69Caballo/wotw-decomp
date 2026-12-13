"""_mbtowc_r tests: reent at S+0x100 whose locale pointer (+0x34) names C-SJIS / C-EUCJP / C-JIS / C / "" / an unknown
locale (or is NULL); input bytes at S+0x200 built from JIS escape sequences, SJIS / EUC lead and trail bytes, ASCII and NUL;
shift state at S+0x400 (0 or 1), output slot S+0x300 prefilled."""

LOCALES = [b"C-SJIS", b"C-EUCJP", b"C-JIS", b"C-JIS", b"C", b"", b"C-UTF8", None]
PIECES = [b"\x1b$B", b"\x1b$@", b"\x1b(B", b"\x1b(J", b"\x1b", b"$", b"(", b"@", b"B", b"J", b"\0", b"\x21", b"\x7e",
          b"\x30\x21", b"\x81\x40", b"\x9f\xfc", b"\xe0\x7f", b"\xef\x80", b"\xa1\xa1", b"\xfe\xa0", b"\xa1", b"\x80", b"\xff", b"a"]


def setup(rng, S):
    p = []

    def put(base, blob):
        blob = bytes(blob) + bytes(-len(blob) % 4)
        p.extend((base + i, int.from_bytes(blob[i:i + 4], "big")) for i in range(0, len(blob), 4))

    loc = rng.choice(LOCALES)
    if loc is None:
        p.append((S + 0x134, 0))
    else:
        put(S + 0x500, loc + b"\0")
        p.append((S + 0x134, S + 0x500))
    put(S + 0x200, b"".join(rng.choice(PIECES) for _ in range(6)) + bytes(8))
    p += [(S + 0x300, 0x77777777), (S + 0x400, rng.choice([0, 1, 5]))]
    return p
