"""Effect-pool tests: pool descriptor at 0x801F7D64 with instance array at S+0x1000 (0xE8 each, +0xE0 = 0xFFFF when dead),
parameter blocks at S+0x4000, emitter slots at S+0x5000 (32 bytes: u16 id, u16 def index at +0x1C, kind byte at +0x1E)
and definition / link / data tables."""
import struct


def setup(rng, S):
    p = []

    def put(base, blob):
        blob = bytes(blob) + bytes(-len(blob) % 4)
        p.extend((base + i, struct.unpack_from(">I", blob, i)[0]) for i in range(0, len(blob), 4))

    nI = rng.randrange(0, 5)
    nE = rng.randrange(0, 5)
    inst = bytearray()
    for i in range(nI):
        r = bytearray(rng.randbytes(0xE8))
        struct.pack_into(">I", r, 0xE0, 0xFFFF if rng.random() < 0.25 else rng.randrange(0x100))
        inst += r
    put(S + 0x1000, inst)
    em = bytearray()
    for i in range(nE):
        r = bytearray(rng.randbytes(32))
        struct.pack_into(">H", r, 0x1C, rng.randrange(4))
        em += r
    put(S + 0x5000, em)
    g = struct.pack(">IHHIHHIIIIIII", S + 0x6000, rng.randrange(1, 0x40), 0, S + 0x4000, rng.randrange(1, 0x40), 0,
                    S + 0x1000, S + 0x7000, S + 0x7800, S + 0x5000, nE, 0, nI)
    put(0x801F7D64, g)
    return p
