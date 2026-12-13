"""CARD helper tests: a control block at S+0x200 (attached flag, result -1 / 0 / -3, sector size) that the
__CARDGetControlBlock stub hands out, and both CARDControl blocks at 0x801EF950 (attached flag, sector size +0xC,
work area +0x80 -> S+0x8000, directory +0x84 one or two 8 KB blocks into it with a check code at +0x1FFA)."""


def setup(rng, S):
    p = [(S + 0x200, rng.choice([0, 1])), (S + 0x204, rng.choice([0, 0xFFFFFFFF, 0xFFFFFFFD])),
         (S + 0x20C, rng.choice([0x2000, 0x4000, 0x8000]))]
    for c in range(2):
        b = 0x801EF950 + c * 0x110
        d = S + 0x8000 + 0x2000 * rng.choice([0, 1, 2])
        p += [(b, rng.choice([0, 1, 1])), (b + 0xC, rng.choice([0x2000, 0x4000])), (b + 0x80, S + 0x8000), (b + 0x84, d),
              (d + 0x1FF8, rng.randrange(1 << 32))]
    return p
