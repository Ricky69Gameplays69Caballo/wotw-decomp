"""EXILock tests: the three EXIControl blocks at 0x801EE120 with lock state (+0xC bit 0x10), queued item count
(+0x24, 0..2) and queued device ids (+0x28 + i * 8) that may repeat the requested device (0..2)."""


def setup(rng, S):
    p = []
    for c in range(3):
        b = 0x801EE120 + c * 0x40
        p += [(b + 0xC, rng.choice([0, 0x10, 0x14, 4])), (b + 0x24, rng.randrange(3))]
        for i in range(3):
            p += [(b + 0x28 + i * 8, rng.randrange(3)), (b + 0x2C + i * 8, 0x80003100)]
    return p
