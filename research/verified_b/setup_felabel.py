"""FE_CLabel::Render tests: label at S+0x100 (visible / highlighted / own-colour / pulsing flags, size factor around
1..1.15, font = the fonts object's text data +0x2568 or +0x91C), MGR = S+0x8000 (fonts S+0x10000, front end
S+0x20000), localised texts at S+0x7000 / S+0x7100 / S+0x7200 (the text stub returns these) of 0..3 lines, and the
shared pulse state at 0x801736D0 .. DA (pulse scale exactly 1.0 or -1.0, steps near 0 / 15)."""
import struct


def f32(v):
    return struct.unpack(">I", struct.pack(">f", v))[0]


def put_str(p, a, s):
    s = s + b"\0" + bytes(-(len(s) + 1) % 4)
    p += [(a + i, int.from_bytes(s[i:i + 4], "big")) for i in range(0, len(s), 4)]


def setup(rng, S):
    L, M, FONTS = S + 0x100, S + 0x8000, S + 0x10000
    p = [(0x801A5B44, M), (M + 0x514, FONTS), (M + 0x518, S + 0x20000), (0x801A5BFC, rng.choice([0, 1]))]
    font = FONTS + rng.choice([0x2568, 0x91C])
    p += [(L + 0x3C, f32(rng.uniform(0, 600))), (L + 0x40, f32(rng.uniform(0, 400))),
          (L + 0x44, rng.choice([0, 1, 1, 1])), (L + 0x4C, rng.choice([0, 1])), (L + 0x50, rng.choice([0, 1])),
          (L + 0x54, rng.choice([0, 1])), (L + 0x74, f32(rng.uniform(4, 40))),
          (L + 0x78, f32(rng.choice([1.0, 1.15, 1.1, 1.01, 0.99, 1.2]))),
          (L + 0x7C, rng.randrange(0x10000) << 16), (L + 0x80, font), (L + 0x84, rng.choice([0, 1])),
          (L + 0x88, (rng.randrange(0x10000) << 16) | (rng.choice([0x24, 0x24, 3]) << 8)),
          (font, FONTS + 0x92C)]
    for k in range(4):
        p.append((L + 0x58 + 4 * k, rng.randrange(256)))
    for a in (S + 0x7000, S + 0x7100, S + 0x7200):
        put_str(p, a, rng.choice([b"", b"PLAY", b"ONE\nTWO", b"A\nB\nC", b"OPTIONS ", b"\n"]))
    p += [(0x801736D0, rng.choice([0, 1])), (0x801736D4, f32(rng.choice([1.0, 1.0, -1.0, 0.5]))),
          (0x801736D8, (rng.choice([0, 1, 14, 15, 25, 0xFF]) << 24) | (rng.randrange(256) << 16)
           | (rng.choice([2, 0xFE, 1]) << 8))]
    return p
