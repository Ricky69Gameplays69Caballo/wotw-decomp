"""GMF parser tests: the PPC read callback at S+0x20 streams a synthetic 'GMF1'/'GMF2' file from S+0x10000. The generator keeps
every file offset consistent with the stream position the parser tracks (objects, material-texture records, packed shader
blocks with stage/type tables and sort triples, texture pair table, texture headers with optional extensions), then pads the
stream with random texel bytes. Globals: texture-id and pair scratch tables at S+0x20000 / S+0x21000, limit 16."""
import struct


def _code(S):
    cur = S + 0x10
    hi, lo = (cur + 0x8000) >> 16, cur & 0xFFFF
    return [0x3CC00000 | hi, 0x80A60000 | lo, 0x2C040000, 0x4182001C, 0x88E50000, 0x98E30000,
            0x38630001, 0x38A50001, 0x3884FFFF, 0x4BFFFFE4, 0x90A60000 | lo, 0x4E800020]


def setup(rng, S):
    gmf2 = rng.random() < 0.6
    out = bytearray()
    w100 = 0xFFFFFFFF if rng.random() < 0.2 else rng.randrange(0x100)
    out += struct.pack(">I", 0x474D4632 if gmf2 else 0x474D4631)
    if rng.random() < 0.05: out[3] = 0x33                  # bad magic
    out += struct.pack(">II", rng.randrange(1 << 32), w100)
    if gmf2: out += struct.pack(">I", rng.randrange(1 << 32))
    nMat = rng.randrange(1, 4)
    nObj = rng.randrange(1, 4)
    nPairs = rng.randrange(0, 3)
    nIds = rng.randrange(0, 3)
    objBase = 0x5000
    hdr = [nMat, nPairs, rng.choice([0, 0xFFFFFFFF]), nIds, 0, objBase, rng.choice([0, 0xFFFFFFFF]), rng.choice([0, 0xFFFFFFFF]),
           rng.choice([0, 0xFFFFFFFF]), 0, rng.randrange(1 << 32), rng.randrange(1 << 32)]
    hsize = 0x30 if gmf2 else 0x2C
    pos_hdr = len(out)
    out += bytes(hsize)
    out += struct.pack(">I", nObj)
    # materials
    refs = [rng.randrange(nObj) for _ in range(nMat)]
    for m in range(nMat):
        rec = bytearray(rng.randbytes(0x94))
        struct.pack_into(">I", rec, 0, objBase + refs[m] * 0x34)
        out += rec
    # objects: tex-record ranges
    counts = [rng.randrange(1, 3) for _ in range(nObj)]
    starts = []
    acc = 0
    for c in counts:
        starts.append(acc)
        acc += c
    # texture records actually read = sum of counts of distinct referenced objects (keyed by +0x20)
    seen = []
    nTex = 0
    for m in range(nMat):
        o = refs[m]
        if starts[o] not in seen:
            seen.append(starts[o])
            nTex += counts[o]
    texBase = len(out) + nObj * 0x34
    for o in range(nObj):
        rec = bytearray(rng.randbytes(0x34))
        struct.pack_into(">II", rec, 0x20, texBase + 12 * starts[o], counts[o])
        struct.pack_into(">f", rec, 0x2C, rng.uniform(-3, 3))
        rec[0x80 - 0x50] = rng.choice([0, 1]); rec[0x81 - 0x50] = rng.choice([0, 1])
        out += rec
    dataBase = texBase + nTex * 0xC
    blob = bytearray()

    def alloc(n):
        off = len(blob)
        blob.extend(bytes(n))
        return off

    texrecs = []
    for t in range(nTex):
        stages = rng.randrange(0, 3)
        P = alloc(16)
        Tt = alloc(8 * (stages + 1))
        Q = alloc(8 * (stages + 5))
        n = rng.randrange(0, 4)
        A = alloc(3 * n + 4)
        Bb = alloc(3 * n + 4)
        X = alloc(8)
        struct.pack_into(">IIII", blob, P, dataBase + X, 0, dataBase + Q, dataBase + Tt)
        types = [rng.choice([0, 1, 0xA, 0xB, 0xC, 5]) for _ in range(stages)]
        for k, ty in enumerate(types): struct.pack_into(">II", blob, Tt + 8 * k, ty, 0)
        struct.pack_into(">II", blob, Tt + 8 * stages, 0xFF, 0)
        for k in range(stages + 5): struct.pack_into(">II", blob, Q + 8 * k, rng.randrange(1 << 32), dataBase + X)
        struct.pack_into(">II", blob, Q + 8 * stages, rng.randrange(1 << 32), dataBase + Bb)
        struct.pack_into(">I", blob, Q + 8 * stages + 0xC, dataBase + A)
        struct.pack_into(">H", blob, Q + 2, n)              # sort-triple count (after the stage-entry words that may overlap it)
        struct.pack_into(">BBH", blob, Q + 8 * stages + 0x18, rng.choice([1, 1, 2]), 0, rng.choice([1, 2, 11]))
        for i in range(3 * n):
            blob[A + i] = rng.choice([0, 0xFF, rng.randrange(256)])
            blob[Bb + i] = rng.randrange(256)
        texrecs.append(struct.pack(">IIBBBB", dataBase + P, rng.choice([0, 1, 5, 0xFFFFFFFF]), 0, rng.randrange(4), rng.choice([0, 1]), rng.randrange(12)))
    for r in texrecs: out += r
    out += blob
    endData = dataBase + len(blob)
    hdr[9] = endData
    if nPairs == 0 and nIds == 0: hdr[1] = 0
    struct.pack_into(">%dI" % (hsize // 4), out, pos_hdr, *hdr[:hsize // 4])
    # pairs: ids, and how many texture headers the parser will expect (qsort is stubbed: count id changes in table order)
    nP = hdr[1] if hdr[1] else nIds
    ids = []
    pairs = bytearray()
    for i in range(nP):
        a = rng.choice([0xFFFFFFFF, 1, 2, 3])
        b = rng.choice([0xFFFFFFFF, 1, 2, 3])
        pairs += struct.pack(">III", a, b, rng.randrange(1 << 32))
        ids += [x for x in (a, b) if x != 0xFFFFFFFF]
    nHdr = 0
    prev = 0xFFFFFFFF
    for x in ids:
        if x != prev: prev = x; nHdr += 1
    out += pairs
    for i in range(nHdr):
        h = bytearray(rng.randbytes(0x2C))
        h[0x24] = rng.randrange(2, 6); h[0x25] = rng.randrange(2, 6)
        ext = rng.random() < 0.7
        struct.pack_into(">I", h, 0x28, 0 if ext else 0xFFFFFFFF)
        out += h
        if ext:
            e = bytearray(rng.randbytes(0x2C))
            e[0] = rng.choice([0, 1]); e[1] = rng.choice([8, 9, 0xE, 4]); e[7] = rng.choice([0, 0, 1, 2])
            struct.pack_into(">H", e, 0xC, rng.choice([16, 24, 256]))
            for k in (0x20, 0x24, 0x28): struct.pack_into(">f", e, k, rng.uniform(0, 4))
            out += e
    if nP and nIds: out += rng.randbytes(nIds * 8)
    out += rng.randbytes(0x1800)
    out += bytes(-len(out) % 4)
    p = [(S + 0x10, S + 0x10000)] + [(S + 0x20 + 4 * i, w) for i, w in enumerate(_code(S))]
    p += [(S + 0x10000 + i, struct.unpack_from(">I", out, i)[0]) for i in range(0, len(out), 4)]
    p += [(0x801886AC, S + 0x20000), (0x801886A8, S + 0x21000), (0x801888EC, 16)]
    return p
