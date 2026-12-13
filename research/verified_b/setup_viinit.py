"""VIInit tests: VI registers random (display control 0xCC002002 with the enable bit set or clear, TV mode bits
0..3, non-interlace bit), boot info 0x800000CC 0 / 1, the initialised flag 0x80259B78, the shadow record
0x801EF5D8 (previous pan position / size / frame-buffer mode words random), and SRAM (the stubbed __OSLockSram
returns S+0x400; its display offset byte +0x10 is -20..20)."""


def setup(rng, S):
    out = [(0xCC002000 + off, rng.getrandbits(32)) for off in range(0, 0x80, 4)]
    out[0] = (0xCC002000, (rng.getrandbits(16) << 16) | (rng.randrange(4) << 8) | (rng.getrandbits(1) << 2) | rng.getrandbits(1))
    out += [(0x800000CC, rng.choice([0, 1])), (0x80259B78, rng.choice([0, 0, 0, 1])), (0x802595E0, 0x80180000),
            (S + 0x410, rng.choice([rng.randrange(-20, 21), -128, 127, 60, -60]) % 256 << 24)]
    for off in range(0xF0, 0x148, 4):
        out.append((0x801EF5D8 + off, rng.getrandbits(32)))
    out.append((0x801EF5D8 + 0x110, rng.choice([0, 1])))
    return out
