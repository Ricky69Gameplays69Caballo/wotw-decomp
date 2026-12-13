"""dvdlow tests: DI registers 0xCC006000..0xCC006024 random (status / cover bits set and masked in all
combinations), the dvdlow state words 0x80259B30..0x80259B74 (flags 0 / 1, times near each other, callbacks null or
the stub 0x800AE250), the work-around command list 0x801EF508 (entry 0..2 commands 1 / 2 / -1 with random
arguments) and the bus clock 0x800000F8."""


def setup(rng, S):
    out = [(0xCC006000 + off, rng.getrandbits(32)) for off in range(0, 0x28, 4)]
    out.append((0x800000F8, rng.choice([0x09A7EC80, 0x0A21FE80])))
    for off in range(0x80259B30, 0x80259B78, 4):
        out.append((off, rng.choice([0, 0, 1, rng.getrandbits(8)])))
    for off in (0x80259B38, 0x80259B3C):
        out.append((off, rng.choice([0, 0x800AE250])))
    out += [(0x80259B40, 0), (0x80259B44, rng.choice([0, 0x100, 0x2000, 0x7FFFFFFF])), (0x80259B74, rng.randrange(3))]
    for i in range(4):
        e = 0x801EF508 + i * 0x14
        out += [(e, rng.choice([1, 2, 0xFFFFFFFF, 0])), (e + 4, rng.getrandbits(32)), (e + 8, rng.getrandbits(16)),
                (e + 0xC, rng.getrandbits(32)), (e + 0x10, rng.choice([0, 0x800AE250]))]
    for off in range(0xB8, 0xD0, 4):
        out.append((0x801EF508 + off, rng.getrandbits(32)))
    return out
