"""Resource file object tests (0x8000A504 ..): obj = S+0x100 with a random file size, buffer size, loaded flag 0 / 1
and store handle; for the relocation table (0x8000A774) obj+4 instead points at 0xD1 pointers into S+0x2000."""


def setup(rng, S):
    p = [(S + 0x104, rng.getrandbits(32)), (S + 0x108, rng.getrandbits(32)), (S + 0x10C, rng.choice([0, 1])),
         (S + 0x110, rng.getrandbits(32)), (S + 0x114, rng.getrandbits(32))]
    if rng.random() < 0.5:
        p[0] = (S + 0x104, S + 0x1000)
        slots = list(range(0xD1))
        rng.shuffle(slots)
        p += [(S + 0x1000 + 4 * i, S + 0x2000 + 4 * s) for i, s in enumerate(slots)]
    return p
