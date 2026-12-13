"""TJ_RenderString tests: font at S+0x1000 (16 glyph sprites of 0x10 bytes with random texel rects, glyph map
+0x800 sending some characters to glyphs and the rest to 0xFF, line height +0x900, space width +0x902, spacing
+0x904 signed, aspect +0x908) and a string of 0..10 characters at S+0x100."""
import struct


def f32(v):
    return struct.unpack(">I", struct.pack(">f", v))[0]


def setup(rng, S):
    F = S + 0x1000
    p = [(F + 0x900, (rng.choice([1, 8, 16, 24, 32]) << 16) | rng.randrange(1, 20)),
         (F + 0x904, rng.choice([0, 1, 2, 0xFFFF, 0xFFFE]) << 16), (F + 0x908, f32(rng.uniform(0.5, 1.5)))]
    for g in range(16):
        p += [(F + g * 0x10 + 4, rng.randrange(1 << 32)), (F + g * 0x10 + 8, rng.randrange(1 << 32)),
              (F + g * 0x10 + 0xC, rng.randrange(1 << 16) << 16)]
    for c in range(0, 256, 4):
        p.append((F + 0x800 + c, int.from_bytes(bytes(rng.choice([0xFF, rng.randrange(16)]) for _ in range(4)), "big")))
    s = bytes(rng.randrange(1, 256) for _ in range(rng.randrange(0, 11))) + b"\0"
    s += bytes(-len(s) % 4)
    p += [(S + 0x100 + k, int.from_bytes(s[k:k + 4], "big")) for k in range(0, len(s), 4)]
    return p
