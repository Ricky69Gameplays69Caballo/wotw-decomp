"""func_8000AFB4 tests. MGR = S+0x8000 with the fonts object (MGR+0x514) at S+0x10000; both font layouts (slots at
+0x92C / +0x1248 and +0x10 / +0x2578) get character maps where about half the characters have glyphs (the control
codes 7..0xB mostly none), glyph rectangles of up to 64 texels, small spacing values and scales. The string at S+0x300
mixes letters with every control code (always followed by a character); the caller colour at S+0x400. With
NO_COLOUR set (setup_fmttext_nocol.py, colour argument 0) the string never selects the caller colour."""
import struct

NO_COLOUR = False
HIGH_CHARS = False                                      # also characters 0x80..0xFF (setup_blockwidth.py)
FONTS = 0x10000


def f32(v):
    return struct.unpack(">I", struct.pack(">f", v))[0]


def setup(rng, S):
    p = [(0x801A5B44, S + 0x8000), (S + 0x8000 + 0x514, S + FONTS)]
    F = S + FONTS
    for base in (0x92C, 0x1248, 0x10, 0x2578):
        g = F + base
        mp = bytearray(256)
        for c in range(256):
            if 7 <= c <= 0xB:
                mp[c] = 0xFF if rng.random() < 0.9 else rng.randrange(0x30)
            else:
                mp[c] = 0xFF if rng.random() < 0.45 else rng.randrange(0x30)
        p += [(g + 0x800 + i, int.from_bytes(mp[i:i + 4], "big")) for i in range(0, 256, 4)]
        for k in range(0x30):
            u, v = rng.randrange(0, 200), rng.randrange(0, 200)
            p += [(g + k * 16 + 4, (rng.randrange(0x10000) << 16) | u), (g + k * 16 + 8, (v << 16) | (u + rng.randrange(0, 65))),
                  (g + k * 16 + 12, ((v + rng.randrange(0, 65)) << 16) | rng.randrange(0x10000))]
        p += [(g + 0x900, (rng.choice([0x1E, 0x11, 8, 0x40]) << 16) | rng.randrange(0, 12)),
              (g + 0x904, (rng.choice([0, 1, 2, 0xFFFF]) << 16) | rng.randrange(0x10000)),
              (g + 0x908, f32(rng.uniform(0.25, 2.0)))]
    codes = [b"\x070", b"\x071", b"\x07z", b"\x09", b"\x0a", b"\x0bA", b"\x0bq"] + [b"\x08" + bytes([c]) for c in b"XxOoTtSsIiDdq"]
    if NO_COLOUR:
        codes.remove(b"\x070")
    if HIGH_CHARS:
        codes += [b"\xe9", b"\x80", b"\xff", b"A\nB"]
    s = b""
    for _ in range(rng.randrange(0, 14)):
        s += rng.choice(codes) if rng.random() < 0.35 else bytes([rng.choice(b"ABCDEFabcdefxyz0123 .!")])
    s += b"\0" + bytes(-(len(s) + 1) % 4)
    p += [(S + 0x300 + i, int.from_bytes(s[i:i + 4], "big")) for i in range(0, len(s), 4)]
    p += [(S + 0x400 + 4 * k, rng.randrange(256)) for k in range(4)]
    return p
