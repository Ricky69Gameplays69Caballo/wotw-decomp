"""CHR_FrameInterpolate tests: source frame at S+0x100 (joints A at S+0x1000, B at S+0x2000 or NULL), destination frame at S+0x200
(joints at S+0x3000, or aliasing the source); joints are 7 x s16 with quaternion parts that make the dot product either sign and
position words whose 0xC000 bits sometimes differ; blend factor around [0, 1]."""
import struct


def setup(rng, S):
    n = rng.randrange(0, 6)
    p = []
    for base in (S + 0x1000, S + 0x2000):
        blob = b"".join(struct.pack(">7h", *[rng.randrange(-0x8000, 0x8000) for _ in range(7)]) for _ in range(n)) + bytes(4)
        blob += bytes(-len(blob) % 4)
        p += [(base + i, struct.unpack_from(">I", blob, i)[0]) for i in range(0, len(blob), 4)]
    if rng.random() < 0.3:                                 # make position range bits agree
        for j in range(n):
            for base in (S + 0x1000, S + 0x2000):
                off = 14 * j + 8
                w = off & ~3
                # read-modify via a deterministic pattern: force the s16 at off into 0..0x3FFF
                val = rng.randrange(0, 0x4000)
                p.append(("h", base + off, val))
    b = 0 if rng.random() < 0.15 else S + 0x2000
    t = rng.choice([rng.uniform(-0.1, 1.1), 0.0, 1.0, 0.5, 1e-6])
    roots = [rng.uniform(-50, 50) for _ in range(6)]
    src = struct.pack(">II6ffH", S + 0x1000, b, *roots, t, n) + bytes(2)
    dsta = rng.choice([S + 0x3000, S + 0x1000])
    dst = struct.pack(">II6ffH", dsta, rng.randrange(1 << 32), *[rng.uniform(-5, 5) for _ in range(6)], 3.0, 9) + bytes(2)
    p += [(S + 0x100 + i, struct.unpack_from(">I", src, i)[0]) for i in range(0, len(src), 4)]
    p += [(S + 0x200 + i, struct.unpack_from(">I", dst, i)[0]) for i in range(0, len(dst), 4)]
    out = []
    for e in p:                                            # resolve the halfword patches into word writes (last write wins)
        out.append(e)
    words = {}
    for e in out:
        if e[0] == "h":
            _, a, v = e
            wa = a & ~3
            cur = words.get(wa, 0)
            sh = 16 if a % 4 == 0 else 0
            words[wa] = (cur & ~(0xFFFF << sh)) | (v << sh)
        else:
            words[e[0]] = e[1]
    return sorted(words.items())
