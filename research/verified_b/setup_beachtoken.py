"""Beach token installer: event object S+0x100 (geometry index +0x3F21, token bytes +0x3F40..), manager at S+0x8000
with geometry array +0x1E8 -> S+0x9000. The stubbed iterator writes a count (0..5) and an entry pointer S+0xC000
into the iterator on the stack."""


def setup(rng, S):
    e = S + 0x100
    out = [(0x801A5B44, S + 0x8000), (S + 0x8000 + 0x1E8, S + 0x9000),
           (e + 0x3F20, rng.randrange(4) << 16)]
    for i in range(0, 8, 4):
        out.append((e + 0x3F40 + i, rng.randrange(1 << 32)))
    for i in range(0, 0x20, 4):
        out.append((S + 0xC000 + i, rng.randrange(1 << 32)))
    return out
