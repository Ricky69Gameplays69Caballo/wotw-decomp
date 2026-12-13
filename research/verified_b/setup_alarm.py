"""Structured memory for the OSAlarm tests: a 0..3 element alarm queue plus the alarm under test at S+0x1000."""
QUEUE = 0x802613A0 - 0x79C0
H = 0x80003300


def setup(rng, S):
    p = []
    n = rng.choice([0, 1, 2, 3])
    addrs = [S + 0x2000 + 0x100 * i for i in range(n)]
    base_hi = rng.choice([0, 0, 0, 1])
    for i, a in enumerate(addrs):
        p += [(a, H), (a + 8, base_hi), (a + 12, rng.getrandbits(30) + i * rng.getrandbits(20)),
              (a + 0x10, addrs[i - 1] if i else 0), (a + 0x14, addrs[i + 1] if i + 1 < n else 0),
              (a + 0x18, 0), (a + 0x1C, rng.choice([0, 0, 1000, 5000])), (a + 0x20, 0), (a + 0x24, rng.getrandbits(8))]
    p += [(QUEUE, addrs[0] if n else 0), (QUEUE + 4, addrs[-1] if n else 0)]
    a = S + 0x1000                                            # the alarm under test
    p += [(a, rng.choice([0, H])), (a + 8, 0), (a + 12, rng.getrandbits(30)), (a + 0x10, 0), (a + 0x14, 0),
          (a + 0x18, rng.choice([0, 0, 0, 0])), (a + 0x1C, rng.choice([0, 0, 2000])), (a + 0x20, rng.choice([0, 0])),
          (a + 0x24, rng.getrandbits(10))]
    if rng.random() < 0.5 and n:                               # sometimes the alarm under test is itself queued (cancel case)
        a2 = addrs[rng.randrange(n)]
        p += [(S + 0x1004, a2)]
    return p
