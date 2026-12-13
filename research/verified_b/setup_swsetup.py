"""__swsetup tests: a FILE at S+0x100 (reent +0x5C -> S+0x400 or none, flags +0xC with SLBF / SNBF / SRD / SWR /
SRW / SEOF mixes, buffer base +0x10 or none, size +0x14), _impure_ptr -> S+0x500, both reents with __sdidinit
(+0x38) 0 or 1."""


def setup(rng, S):
    flags = rng.choice([0, 1, 2, 4, 8, 0x10, 0x14, 0x34, 0x11, 0x12, 0x19, 0x18]) | rng.choice([0, 0, 0x8000])
    return [(S + 0x15C, rng.choice([S + 0x400, 0])), (S + 0x10C, flags << 16), (S + 0x110, rng.choice([S + 0x800, 0])),
            (S + 0x114, rng.choice([0x400, 0x80])), (0x802613A0 - 0x7ED4, S + 0x500),
            (S + 0x438, rng.choice([0, 1])), (S + 0x538, rng.choice([0, 1]))]
