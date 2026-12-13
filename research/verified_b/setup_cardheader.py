"""func_80008454 tests: ctx = S+0x100 whose save name at +8 is 0..32 printable characters (32 overflows the padded
name by its terminator, as in the original), out = S+0x10000."""


def setup(rng, S):
    n = rng.choice([0, 1, 5, 12, 20, 31, 31, 32])
    blob = bytes(rng.randrange(0x21, 0x7F) for _ in range(n)) + b"\0"
    blob += bytes(-len(blob) % 4)
    return [(S + 0x108 + i, int.from_bytes(blob[i:i + 4], "big")) for i in range(0, len(blob), 4)]
