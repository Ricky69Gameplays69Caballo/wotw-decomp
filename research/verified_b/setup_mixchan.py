"""MIX channel tests: voice index (0, 5 or 63) in the PB at S+0x100, random pan / surround attenuations (channel + 0x20..0x34,
normally set by the stubbed __MIXSetPan) and their stale volumes, sound mode 0..4 at 0x80259EA0."""


def setup(rng, S):
    idx = rng.choice([0, 5, 63])
    c = 0x80243580 + idx * 0x60
    p = [(S + 0x100 + 0x18, idx), (0x80259EA0, rng.choice([0, 1, 2, 3, 4]))]
    for off in range(0x20, 0x38, 4):
        p.append((c + off, rng.choice([0, 0, rng.randint(-960, 0), rng.randint(-300, 60), -904, 60]) & 0xFFFFFFFF))
    for off in range(0x38, 0x60, 4):
        p.append((c + off, rng.getrandbits(32)))
    return p
