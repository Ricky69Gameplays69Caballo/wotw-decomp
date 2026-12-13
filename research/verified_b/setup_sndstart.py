"""Voice-start tests: bank at S+0x100 (ARAM base, sample table at S+0x1000 with 0xF4-byte samples: stereo / streamed / loop
flags, option bits 4/8/0x40, gain, start/end, rate, second-channel descriptor), voice slots at 0x8020741C (some in use),
streams at 0x8020921C, channel table at 0x80204E1C (voice records with loop positions in S+0x4000), open-file table with the
bank, handle table with a few free (negative) entries."""
import struct


def setup(rng, S):
    p = []

    def put(base, blob):
        blob = bytes(blob) + bytes(-len(blob) % 4)
        p.extend((base + i, struct.unpack_from(">I", blob, i)[0]) for i in range(0, len(blob), 4))

    put(S + 0x100, struct.pack(">II", 0, rng.randrange(1 << 24)) + bytes(0x30) + struct.pack(">I", S + 0x1000))
    smp = bytearray()
    for i in range(4):
        r = bytearray(rng.randbytes(0xF4))
        struct.pack_into(">IIII", r, 0, rng.choice([0, 1]), rng.choice([0, 0, 1]), rng.choice([0, 1]), rng.choice([0, 4, 8, 0x40, 0x4C]))
        struct.pack_into(">f", r, 0x10, rng.uniform(0, 1))
        st = rng.randrange(0, 0x20000)
        struct.pack_into(">II", r, 0x14, st, st + rng.choice([0x100, 0x8000, 0x18000, 0x30000]))
        struct.pack_into(">I", r, 0x2C, rng.choice([32000, 22050, 48000]))
        struct.pack_into(">I", r, 0x84, rng.randrange(1 << 20))
        struct.pack_into(">I", r, 0x9C, rng.choice([32000, 22050]))
        smp += r
    put(S + 0x1000, smp)
    slots = bytearray()
    full = rng.random() < 0.1
    for k in range(64):
        s = bytearray(0x64)
        struct.pack_into(">I", s, 0x5C, 1 if (full or rng.random() < 0.5) else 0)
        slots += s
    put(0x8020741C, slots)
    for k in range(3):
        st = bytearray(0xF0)
        struct.pack_into(">II", st, 0x5C, rng.randrange(0x10000), rng.randrange(0x10000))
        struct.pack_into(">I", st, 0x7C, rng.choice([0x8000, 0x10000, 0x20000]))
        put(0x8020921C + 0xF0 * k, st)
    for c in range(4):
        put(0x80204E1C + 0x98 * c, struct.pack(">II", 0, S + 0x4000 + 0x200 * c))
        v = bytearray(0x1B0)
        struct.pack_into(">HH", v, 0x1AA, rng.randrange(4), rng.randrange(0x10000))
        put(S + 0x4000 + 0x200 * c, v)
    files = [0] * 64
    k = rng.randrange(32)
    files[2 * k], files[2 * k + 1] = S + 0x100, rng.randrange(100)
    put(0x80204A60, struct.pack(">64I", *files))
    hs = [rng.choice([0, 5, 0xFFFFFFFF]) for _ in range(128)]
    put(0x80208E1C, struct.pack(">128I", *hs))
    p.append((0x80259730, rng.choice([1, 1, 1, 0])))
    return p
