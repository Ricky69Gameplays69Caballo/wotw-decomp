"""Random SRAM control block contents at 0x801ED6A0 (sram image, offset, locked/enabled flags)."""
SCB = 0x801ED6A0


def setup(rng, S):
    p = []
    for i in range(0, 0x40, 4):
        p.append((SCB + i, rng.getrandbits(32)))
    p.append((SCB + 0x13 - 0x13 + 0x10, rng.choice([0, 0x01020304, 0xFF020304, 0x00000007, 0x00000004, 0x00000043])))
    p.append((SCB + 0x3C, rng.choice([0x5000C0C0, 0x00000000, 0x7C00FFFF, 0x50000000, 0x00C0AAAA, 0x12345678]) ))
    p += [(SCB + 0x40, rng.choice([0, 0x10, 0x14, 0x20, 0x40])), (SCB + 0x44, rng.choice([0, 1])), (SCB + 0x48, rng.choice([0, 0, 0, 1])),
          (SCB + 0x4C, rng.choice([0, 1]))]
    return p
