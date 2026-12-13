"""TJ printf tests: text object at S+0x100 (font +0 -> S+0x1000 with line height +0x900, size +4, colour +8, flags
+0xC 0..7), a format string at S+0x300 using the integer / string arguments (int, string S+0x400, int, int) and a
random string at S+0x400; _impure_ptr -> S+0x4000 with a null locale pointer for vsprintf."""
import struct

FMTS = [b"%d %s %x %u", b"SCORE %05d", b"plain", b"%3d|%-6s|%o", b"", b"%%%d%%"]


def f32(v):
    return struct.unpack(">I", struct.pack(">f", v))[0]


def setup(rng, S):
    p = [(S + 0x100, S + 0x1000), (S + 0x104, f32(rng.uniform(4, 40))), (S + 0x108, rng.randrange(1 << 32)),
         (S + 0x10C, rng.randrange(8) << 16), (S + 0x1900, rng.choice([1, 8, 16, 24]) << 16),
         (0x802613A0 - 0x7ED4, S + 0x4000), (S + 0x4034, 0)]

    def put(base, blob):
        blob = bytes(blob) + b"\0" + bytes(-(len(blob) + 1) % 4)
        p.extend((base + i, int.from_bytes(blob[i:i + 4], "big")) for i in range(0, len(blob), 4))

    put(S + 0x300, rng.choice(FMTS))
    put(S + 0x400, bytes(rng.choice(b"abcXYZ019 ") for _ in range(rng.randrange(0, 12))))
    return p
