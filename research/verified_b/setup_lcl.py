"""libstdc++ locale tests: classic impl pointer (SDA 0x80259960) -> impl A at S+0x100 or B at S+0x180, each with a
thunk vtable (+0x18) at S+0x200 / S+0x240 whose add-ref / remove-ref slots carry small deltas and point at stubbed
functions; impl facet arrays (+0) at S+0x300 with counts (+4) 0..8; a facet id at S+0x400; a locale object at S+0x500
holding A or B; the ios_base::Init count (SDA 0x80259964)."""


def setup(rng, S):
    out = [(0x80259964, rng.choice([0, 1, 2, 0xFFFFFFFF, 5])), (0x80259960, rng.choice([S + 0x100, S + 0x180]))]
    for impl, vt in ((S + 0x100, S + 0x200), (S + 0x180, S + 0x240)):
        out += [(impl, S + 0x300), (impl + 4, rng.randrange(9)), (impl + 0x18, vt),
                (vt + 0x10, (rng.choice([0, 4, 8, -4]) & 0xFFFF) << 16), (vt + 0x14, 0x80091AEC),
                (vt + 0x18, (rng.choice([0, 4, 8, -4]) & 0xFFFF) << 16), (vt + 0x1C, 0x80091B68)]
    for k in range(8):
        out.append((S + 0x300 + 4 * k, rng.choice([0, rng.getrandbits(32)])))
    out += [(S + 0x400, rng.randrange(10)), (S + 0x500, rng.choice([S + 0x100, S + 0x180])),
            (S + 0x600, rng.choice([S + 0x100, S + 0x180]))]
    return out
