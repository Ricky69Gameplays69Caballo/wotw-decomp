"""Mesh cull tests: object at S+0x100 (threshold +0x30), mesh at S+0x200 (data +0 -> S+0x300, value count +0x15);
data: display list S+0x1000 (vertex count at +1, entries from +3), descriptor table S+0x400 (positions +0xC ->
S+0x8000 with count +0xA below / above 0xFF, per-vertex values at entry i +0x1C -> S+0x2000), attribute list
S+0x600 of {type, format} pairs ending in 0xFF after 2..5 pairs (or empty, with the terminator repeated at entry 2)."""
import struct


def setup(rng, S):
    C = S + 0x100
    p = [(C + 0x30, rng.choice([0, 1, 0x40, 0x80, 0xFF, 0x100]) << 16), (S + 0x200, S + 0x300),
         (S + 0x214, rng.randrange(0, 40) << 16), (S + 0x300, S + 0x1000), (S + 0x308, S + 0x400), (S + 0x30C, S + 0x600)]
    npairs = rng.randrange(2, 6)
    stride = 0
    for k in range(npairs):
        t, f = rng.choice([0, 1, 2]), rng.choice([1, 2, 3])
        p += [(S + 0x600 + 8 * k, t), (S + 0x604 + 8 * k, f)]
        stride += 1 if (f == 2 or t == 0) else 2
    p.append((S + 0x600 + 8 * npairs, 0xFF))
    if rng.random() < 0.15:
        p += [(S + 0x600, 0xFF), (S + 0x610, 0xFF)]          # empty list (terminator also at entry 2)
        stride = 0
        npairs = 2
    nverts = rng.choice([8, 0x40, 0xFE, 0xFF, 0x120])
    p += [(S + 0x400 + 0xC, S + 0x8000), (S + 0x408, nverts)]
    for slot in range(2, 8):
        p.append((S + 0x400 + slot * 8 + 0x1C, S + 0x2000))
    n = rng.randrange(0, 24)
    blob = bytearray(4 + n * max(stride, 1) + 8)
    blob[1:3] = n.to_bytes(2, "big")
    for j in range(len(blob) - 3):
        blob[3 + j] = rng.choice([rng.randrange(256), rng.randrange(8)])
    for k in range(0, len(blob), 4):
        p.append((S + 0x1000 + k, int.from_bytes(bytes(blob[k:k + 4]).ljust(4, b"\0"), "big")))
    for k in range(0, 0x60, 4):
        p.append((S + 0x2000 + k, int.from_bytes(bytes(rng.choice([0, 0x7F, 0x80, 0xFF, rng.randrange(256)]) for _ in range(4)), "big")))
    return p
