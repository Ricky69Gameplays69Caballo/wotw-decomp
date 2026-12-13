"""GAD (0x47414403) loader tests: a tiny PPC read callback at S+0x20 copies r4 bytes from a stream cursor (S+0x10) to r3, over a synthetic
file at S+0x1000: 16-byte header (magic, entry count A, entry count B, data size) then data holding A 32-byte entries, B 32-byte entries
and one 0x60-byte block per entry (offsets / flags randomised so both relocation branches run)."""
import struct


def _code(S):
    cur = S + 0x10
    hi, lo = (cur + 0x8000) >> 16, cur & 0xFFFF
    w = [
        0x3CC00000 | hi,          # lis r6, hi(cur)
        0x80A60000 | lo,          # lwz r5, lo(cur)(r6)
        0x2C040000,               # loop: cmpwi r4, 0
        0x4182001C,               # beq done (+0x1C)
        0x88E50000,               # lbz r7, 0(r5)
        0x98E30000,               # stb r7, 0(r3)
        0x38630001,               # addi r3, r3, 1
        0x38A50001,               # addi r5, r5, 1
        0x3884FFFF,               # addi r4, r4, -1
        0x4BFFFFE4,               # b loop (-0x1C)
        0x90A60000 | lo,          # done: stw r5, lo(cur)(r6)
        0x4E800020,               # blr
    ]
    return w


def setup(rng, S):
    nA = rng.randrange(1, 5)
    nB = rng.randrange(0, 4)
    base_p = (nA + nB) * 32
    size = base_p + nA * 0x60
    data = bytearray(rng.randbytes(size))
    for i in range(nA):
        e = 32 * i
        struct.pack_into(">I", data, e + 4, 0xFFFFFFFF if rng.random() < 0.7 else rng.randrange(1 << 32))
        struct.pack_into(">II", data, e + 8, rng.choice([0, 1]), rng.randrange(nA))
        for k in range(3): struct.pack_into(">f", data, e + 0x10 + 4 * k, rng.uniform(-100, 100))
        struct.pack_into(">I", data, e + 0x1C, base_p + 0x60 * i)
        p = base_p + 0x60 * i
        struct.pack_into(">I", data, p + 0x10, rng.choice([0, rng.randrange(1 << 32)]))
        for k in range(3):
            struct.pack_into(">I", data, p + 0x18 + 8 * k, rng.choice([0, 1]))
            struct.pack_into(">I", data, p + 0x30 + 8 * k, rng.choice([0, 1]))
        for k in range(6): struct.pack_into(">f", data, p + 0x44 + 4 * k, rng.uniform(-10, 10))
    magic = 0x47414403 if rng.random() < 0.85 else 0x47414402
    blob = struct.pack(">IIII", magic, nA, nB, size) + bytes(data)
    blob += bytes(-len(blob) % 4)
    p = [(S + 0x10, S + 0x1000)] + [(S + 0x20 + 4 * i, w) for i, w in enumerate(_code(S))]
    p += [(S + 0x1000 + i, struct.unpack_from(">I", blob, i)[0]) for i in range(0, len(blob), 4)]
    return p
