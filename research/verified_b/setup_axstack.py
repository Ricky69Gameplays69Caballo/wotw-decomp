"""AX voice stack tests: voices (0x150-byte VPB stand-ins) at S+0x1000 + 0x200*k linked into the per-priority stacks
(heads at 0x80229E90, tails at 0x80229F10, 32 priorities); the free stack (priority 0) is often empty."""
import struct


def setup(rng, S):
    p = []

    def put(base, blob):
        blob = bytes(blob) + bytes(-len(blob) % 4)
        p.extend((base + i, struct.unpack_from(">I", blob, i)[0]) for i in range(0, len(blob), 4))

    heads = [0] * 32
    tails = [0] * 32
    vs = [S + 0x1000 + 0x200 * k for k in range(12)]
    rng.shuffle(vs)
    used = 0
    for prio in range(0, 6):
        if prio == 0 and rng.random() < 0.6: continue
        n = rng.randrange(0, 4)
        chain = vs[used:used + n]
        n = len(chain)
        used += n
        for j, v in enumerate(chain):
            blob = bytearray(0x150)
            struct.pack_into(">II", blob, 0, chain[j + 1] if j + 1 < n else 0, chain[j - 1] if j > 0 else 0)
            struct.pack_into(">III", blob, 0xC, prio, rng.choice([0, 0x8009D480]), rng.randrange(100))
            struct.pack_into(">H", blob, 0x146, rng.choice([0, 1]))
            put(v, blob)
        if n:
            heads[prio], tails[prio] = chain[0], chain[-1]
    put(0x80229E90, struct.pack(">32I", *heads) + struct.pack(">32I", *tails))
    return p
