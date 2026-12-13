"""Named-object list tests without null elements (lookups dereference every element): list S+0x100 (index byte 0..4, count 0..4, array S+0x200, vtable S+0x300 with factory at
stub 0x800AE250), elements S+0x400 + i * 0x40 (or null) with names S+0x800 + i * 0x20, value, flag and a shared
vtable S+0x380 whose slots point at the stubs 0x800B269C / 0x800B26C4 / 0x800B6D8C / 0x800BF4C4 / 0x800C6D64.
MGR = S+0x8000 with front end S+0x9000 (counter byte +0x433)."""
FNS = {0x8: 0x800B269C, 0x10: 0x800B26C4, 0x18: 0x800B6D8C, 0x20: 0x800BF4C4, 0x28: 0x800C6D64}


def setup(rng, S):
    cnt = rng.randrange(5)
    p = [(S + 0x100, (rng.randrange(5) << 24) | (cnt << 16)), (S + 0x104, S + 0x200), (S + 0x108, S + 0x300),
         (S + 0x308, rng.choice([0, 4, 0xFFFC]) << 16), (S + 0x30C, 0x800AE250),
         (0x801A5B44, S + 0x8000), (S + 0x8518, S + 0x9000)]
    for slot, fn in FNS.items():
        p += [(S + 0x380 + slot, rng.choice([0, 8, 0xFFF8]) << 16), (S + 0x380 + slot + 4, fn)]
    for i in range(4):
        e = S + 0x400 + i * 0x40
        p += [(S + 0x200 + 4 * i, e), (e, S + 0x800 + i * 0x20), (e + 0xC, rng.choice([0, 1])),
              (e + 0x10, S + 0x380)]
    return p
