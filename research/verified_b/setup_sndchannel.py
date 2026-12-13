"""Sound channel tests: voice list 0x80254B78 with 0..4 voices (count 0x80259F3C) pointing at voice records
S+0x200 + k * 0x20 (handle +0xC = channel record S+0x400 + k * 0x20 address used as its handle, sample +8 ->
S+0x600 + k * 0x10 with reference count +0x99); the lookup stub returns S+0x100 (a channel with idle flag +0x80
and current value +0x84)."""


def setup(rng, S):
    n = rng.randrange(5)
    p = [(0x802613A0 - 0x7464, n), (S + 0x180, rng.choice([0, 1])), (S + 0x184, rng.choice([0xFFFFFFFF, 5, 0]))]
    for k in range(4):
        v = S + 0x200 + k * 0x20
        p += [(0x80254B78 + 4 * k, v), (v, rng.randrange(1 << 32)), (v + 8, S + 0x600 + k * 0x10), (v + 0xC, S + 0x400 + k * 0x20),
              (S + 0x600 + k * 0x10 + 0x98, rng.randrange(1, 5) << 16)]
    return p


def args(rng):
    return rng.choice([0xFFFFFFFF, 0x81600400, 7])

