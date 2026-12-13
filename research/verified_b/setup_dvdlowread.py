"""dvdlow read-path tests: the previous read (work-around record 0x801EF5C4..: length 0x8000 at offset 0x100000, so
its last 32 KB block is 0x20) and read offsets (args) in the same block, the next ones, far away or zero; work-around
type 0x80259B54 0 / 1 / 2, first-read flag 0x802595D8, last read end time 0x80259B60 (now, long ago, in the future),
seek base 0x80259B58, the current disk ID (stubbed DVDGetCurrentDiskID returns S+0x500, streaming byte +8), the
command list 0x801EF508 and the bus clock."""

OFFS = [0x100000, 0x108000, 0x110000, 0x118000, 0x200000, 0, 0x7FFF, 0xFFFFF]


def args(rng):
    return rng.choice(OFFS) + rng.choice([0, 0, 0x10])


def setup(rng, S):
    out = [(0x800000F8, rng.choice([0x09A7EC80, 0x0A21FE80])), (0x801EF508 + 0xBC, rng.choice([0x8000, 0x8000, 0x20])),
           (0x801EF508 + 0xC0, rng.choice([0x100000, 0x100000, 0x50000, 0])), (0x80259B54, rng.choice([0, 1, 1, 1, 2])),
           (0x802595D8, rng.choice([0, 0, 1])), (0x80259B58, rng.getrandbits(20)),
           (0x80259B60, rng.choice([0, 0, 0xFFFFFFFF, 0x10])), (0x80259B64, rng.choice([0, 0x100, 0xFFFF0000])),
           (S + 0x508, rng.choice([0, 1]) << 24), (0x80259B74, rng.randrange(3)),
           (0x80259B38, rng.choice([0, 0x800AE250]))]
    for i in range(3):
        e = 0x801EF508 + i * 0x14
        out += [(e, rng.choice([1, 2, 0xFFFFFFFF])), (e + 4, rng.getrandbits(32)), (e + 8, rng.getrandbits(16)),
                (e + 0xC, rng.getrandbits(32)), (e + 0x10, 0x800AE250)]
    return out
