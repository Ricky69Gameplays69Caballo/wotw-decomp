"""Joint-matrix builder tests: character at S+0x4000 whose joint table (+0x34) at S+0x8000 holds n 0x38-byte joints (u16 depth,
pos at +4, bind data at +0x10); frame at S+0x100 with joints at S+0x1000 (and S+0x2000 when blended). Joint words mix the
translation flag (0x8000 / 0x4000), unit scale (128 = 1.0) and arbitrary scale; quaternions are normalised s16 values."""
import math, struct


def setup(rng, S):
    n = rng.randrange(1, 9)
    p = []

    def put(base, blob):
        blob = bytes(blob) + bytes(-len(blob) % 4)
        p.extend((base + i, struct.unpack_from(">I", blob, i)[0]) for i in range(0, len(blob), 4))

    for base in (S + 0x1000, S + 0x2000):
        blob = bytearray()
        for _ in range(n):
            q = [rng.uniform(-1, 1) for _ in range(4)]
            l = math.sqrt(sum(x * x for x in q)) or 1
            q = [int(x / l * 32000) for x in q]
            r = rng.random()
            if r < 0.3: tail = [128, 128, 128]
            elif r < 0.6: tail = [rng.randrange(1, 400), rng.randrange(1, 400), rng.randrange(1, 400)]
            else: tail = [0x8000 | rng.randrange(0x8000), rng.randrange(-2000, 2000), rng.randrange(-2000, 2000)]
            blob += struct.pack(">4h3H", *q, *[t & 0xFFFF for t in tail])
        put(base, blob)
    jt = bytearray()
    depth = 0
    for j in range(n):
        d = rng.randrange(0, min(depth + 2, 5))
        depth = d
        jt += struct.pack(">HH3f", d, 0, *[rng.uniform(-3, 3) for _ in range(3)])
        jt += struct.pack(">10f", *[rng.uniform(-1, 1) for _ in range(10)])
    put(S + 0x8000, jt)
    b = 0 if rng.random() < 0.5 else S + 0x2000
    put(S + 0x100, struct.pack(">II6ffHH", S + 0x1000, b, *[rng.uniform(-5, 5) for _ in range(6)], rng.uniform(0.05, 0.95), n, 0))
    p.append((S + 0x4000 + 0x34, S + 0x8000))
    p.append((S + 0x80, n))                                # end joint for the "=..." argument is read from here by nobody; kept for reference
    return p
