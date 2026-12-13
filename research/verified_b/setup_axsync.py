"""__AXSyncPBs tests: up to 12 voices (0x200-byte records at S+0x1000) linked into random priority stacks (heads at
0x80229E90), with DSP PB index, depop / sync flags, running state, SRC / low-pass / mixer selectors; DSP cycle budget at
0x80259E78 sometimes too small so voices get dropped."""
import struct


def setup(rng, S):
    p = []

    def put(base, blob):
        blob = bytes(blob) + bytes(-len(blob) % 4)
        p.extend((base + i, struct.unpack_from(">I", blob, i)[0]) for i in range(0, len(blob), 4))

    heads = [0] * 32
    vs = [S + 0x1000 + 0x200 * k for k in range(12)]
    rng.shuffle(vs)
    used = 0
    for prio in [0] + rng.sample(range(1, 32), 5):
        n = rng.randrange(0, 4)
        chain = vs[used:used + n]
        n = len(chain)
        used += n
        for j, v in enumerate(chain):
            b = bytearray(0x200)
            struct.pack_into(">I", b, 0, chain[j + 1] if j + 1 < n else 0)
            struct.pack_into(">II", b, 0x18, rng.randrange(64), rng.randrange(1 << 32))
            struct.pack_into(">II", b, 0x20, rng.choice([0, 1]), rng.randrange(1 << 32))
            struct.pack_into(">I", b, 0x28, rng.choice([0, 0, 3]))
            struct.pack_into(">HHHH", b, 0x140, rng.choice([0, 2, 1]), 0, rng.randrange(0x10000), rng.choice([0, 1, 1]))
            struct.pack_into(">H", b, 0x1DE, rng.randrange(5))
            struct.pack_into(">H", b, 0x1F2, rng.choice([0, 1]))
            put(v, b)
        if n: heads[prio] = chain[0]
    put(0x80229E90, struct.pack(">32I", *heads))
    for k in range(64):
        p.append((0x80231D80 + 0xF4 * k + 0xC, rng.choice([0, 1])))     # state halfword at +0xE in the low half
    p.append((0x80259E78, rng.choice([0x10000, 0x40000, 0xFFFFFFFF, 0x20000])))
    return p
