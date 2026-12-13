"""Effect spawn tests: effect state 0x801F7D64 (data bank +0 -> S+0x8000 or none with template size +4, free list
+0x14 -> S+0x1000, particle records +0x18 -> S+0x2000, emitters +0x1C -> S+0x3000 with count +0x20 0..3), particle
templates at S+0x400 and per-particle data at S+0x600 (random)."""


def setup(rng, S):
    p = [(0x801F7D64, rng.choice([S + 0x8000, 0])), (0x801F7D68, rng.choice([0, 4, 8, 0x10]) << 16),
         (0x801F7D78, S + 0x1000), (0x801F7D7C, S + 0x2000), (0x801F7D80, S + 0x3000), (0x801F7D84, rng.randrange(4))]
    for k in range(0, 0x200, 4):
        p += [(S + 0x400 + k, rng.randrange(1 << 32)), (S + 0x600 + k, rng.randrange(1 << 32))]
    return p


def args(rng):
    return rng.choice([0x81600600, 0])          # per-particle data: the buffer at S+0x600 or none

