"""Card file name compare tests: directory entry S+0x100 (name at +8, 32 bytes, maybe unterminated) against the
name at S+0x200: equal, prefixes either way, one changed byte, high-bit bytes and 32 / 33 character names."""


def _bytes(p, base, data):
    data = data + bytes(-len(data) % 4)
    return [(base + i, int.from_bytes(data[i:i + 4], "big")) for i in range(0, len(data), 4)]


def setup(rng, S):
    n = rng.choice([0, 1, 5, 12, 31, 32, 33])
    name = bytes(rng.choice(b"abcXYZ019_\x80\xff") for _ in range(n))
    mode = rng.randrange(6)
    other = bytearray(name)
    if mode == 1 and other:
        other[rng.randrange(len(other))] ^= rng.choice([1, 0x80])
    elif mode == 2:
        other = other[:rng.randrange(len(other) + 1)]
    elif mode == 3:
        other += bytes([rng.choice(b"az\x80")])
    entry = (bytes(name) + b"\0")[:32] if mode != 4 else bytes(name)[:32]
    entry = entry.ljust(36, bytes([rng.choice([0, 0x41])]))
    return _bytes(None, S + 0x108, entry) + _bytes(None, S + 0x200, bytes(other) + b"\0" + bytes(rng.choice([b"", b"q"])))
