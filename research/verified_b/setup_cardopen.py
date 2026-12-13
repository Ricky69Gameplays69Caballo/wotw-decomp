"""CARD open / file-number / create tests: a control block at S+0x100 (attached flag, block count +0x10, disk ID
+0x10C -> S+0x900 or __CARDDiskNone 0x801EFB70, created entry +0xBC / start +0xBE, file info +0xC0 -> S+0x980,
callback +0xD0) that both CARDControl slots at 0x801EF950 mirror, a 127-entry directory at S+0x1000 whose
__CARDGetDirBlock stub returns it (entries unused 0xFF / matching / foreign, names "F0".."F3", start blocks), and
the file name "F<n>" at S+0x800."""


def setup(rng, S):
    C = S + 0x100
    p = []
    disk = rng.choice([S + 0x900, 0x801EFB70])
    p += [(S + 0x900, 0x47544A45), (S + 0x904, 0x354C0000)]
    for blk in (C, 0x801EF950, 0x801EF950 + 0x110):
        p += [(blk, rng.choice([0, 1, 1, 1])), (blk + 0x10, rng.choice([8, 0x40, 0x800]) << 16), (blk + 0x10C, disk),
              (blk + 0xBC, (rng.randrange(127) << 16) | rng.randrange(1 << 16)), (blk + 0xC0, S + 0x980),
              (blk + 0xD0, rng.choice([0, 0x80003100])), (blk + 0x84, S + 0x1000)]
    name = rng.randrange(4)
    p.append((S + 0x800, ((0x46 << 24) | ((0x30 + name) << 16)) if rng.random() < 0.9 else 0x46303300))
    for i in range(127):
        e = S + 0x1000 + i * 0x40
        kind = rng.choice([0xFF, 0xFF, 1, 1, 2])
        if kind == 0xFF:
            p.append((e, 0xFF000000 | rng.randrange(1 << 24)))
            continue
        p += [(e, 0x47544A45 if kind == 1 else 0x41424344), (e + 4, 0x354C0000 if kind == 1 else 0x30310000),
              (e + 8, (0x46 << 24) | ((0x30 + rng.randrange(6)) << 16) | rng.choice([0, 0x3100])),
              (e + 0x34, rng.choice([2, 4, 5, 0x40, 0x7FF]))]
    if rng.random() < 0.3:                      # full-length (32-character) names, with or without a longer file name
        long_name = b"ABCDEFGHIJKLMNOPQRSTUVWXYZ012345"
        e = S + 0x1000 + rng.randrange(4) * 0x40
        p += [(e, 0x47544A45), (e + 4, 0x354C0000)]
        p += [(e + 8 + k, int.from_bytes(long_name[k:k + 4], "big")) for k in range(0, 32, 4)]
        tail = rng.choice([b"\0\0\0\0", b"X\0\0\0"])
        blob = long_name + tail
        p += [(S + 0x800 + k, int.from_bytes(blob[k:k + 4], "big")) for k in range(0, 36, 4)]
    return p
