"""Voice bookkeeping tests: handle list at 0x8020901C (count at 0x80259790) pointing at handles in S+0x1000 whose last-refresh
frame (+0x90) is near the audio frame counter; 64 voice slots at 0x8020741C (channel index, active flags, last position) with
channel headers in S+0x4000 carrying the play position at +0x1B2/+0x1B4."""
import struct


def setup(rng, S):
    p = []

    def put(base, blob):
        blob = bytes(blob) + bytes(-len(blob) % 4)
        p.extend((base + i, struct.unpack_from(">I", blob, i)[0]) for i in range(0, len(blob), 4))

    now = rng.randrange(10, 1000)
    n = rng.randrange(0, 6)
    lst = []
    for i in range(8):
        h = S + 0x1000 + 0x100 * i
        put(h, bytes(0x90) + struct.pack(">i", now - rng.choice([0, 1, 2, 3, 5])))
        lst.append(h if (i < n and rng.random() < 0.85) else 0)
    put(0x8020901C, struct.pack(">8I", *lst))
    slots = bytearray()
    for k in range(64):
        s = bytearray(0x64)
        struct.pack_into(">I", s, 0, rng.randrange(4))
        struct.pack_into(">I", s, 0x48, rng.choice([0, 1, 1]))
        struct.pack_into(">I", s, 0x4C, rng.randrange(0, 0x30000))
        struct.pack_into(">I", s, 0x5C, rng.choice([0, 1, 1]))
        slots += s
    put(0x8020741C, slots)
    for c in range(4):
        put(0x80204E20 + 0x98 * c, struct.pack(">I", rng.choice([0, S + 0x4000 + 0x200 * c])))
        v = bytearray(0x1B8)
        struct.pack_into(">HH", v, 0x1B2, rng.randrange(3), rng.randrange(0x10000))
        put(S + 0x4000 + 0x200 * c, v)
    p += [(0x80259790, n), (0x80259750, now), (0x802597A0, rng.choice([0, 500, 999])), (0x802597A4, rng.randrange(100))]
    return p
