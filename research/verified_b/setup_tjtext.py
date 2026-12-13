"""TJ_RenderFormattedString tests: text data at S+0x100 = { font, size, colour S+0x400, flags 0..7 }, format at S+0x300
with zero to six integer conversions (the variadic integers come from the argument spec) and 0..5 lines, including
empty lines and a trailing newline. vsprintf / strtok run as the original library code."""
import struct

FMTS = [b"", b"Hello", b"Hello\nWorld", b"%d\n%d\n%d", b"A%xB", b"\n\nX", b"one\ntwo\nthree\nfour\n", b"%c%c\n%u",
        b"%d %d %d\n%d %d %d", b"x\n", b"\n", b"a\nb\nc\nd\ne", b"%5d|\n%-4x|", b"PRESS %c START"]


def setup(rng, S):
    font = S + 0x10000 + rng.choice([0x92C, 0x10])
    p = [(S + 0x100, font), (S + 0x104, struct.unpack(">I", struct.pack(">f", rng.uniform(4.0, 40.0)))[0]),
         (S + 0x108, S + 0x400), (S + 0x10C, rng.randrange(8) << 16)]
    fmt = rng.choice(FMTS) + b"\0"
    fmt += bytes(-len(fmt) % 4)
    p += [(S + 0x300 + i, int.from_bytes(fmt[i:i + 4], "big")) for i in range(0, len(fmt), 4)]
    return p
