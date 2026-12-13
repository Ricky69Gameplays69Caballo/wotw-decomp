"""__DSP_insert_task tests: an existing, consistently linked list of 0..4 tasks (S+0x1000 + k*0x100) with sorted random
priorities (duplicates likely), and the new task at S+0x100 with a random priority; empty list when the count is 0."""


def setup(rng, S):
    n = rng.randrange(5)
    ts = [S + 0x1000 + k * 0x100 for k in range(n)]
    pr = sorted(rng.choice([0, 1, 2, 5, 9, 0xFFFFFFFF]) for _ in ts)
    p = [(S + 0x104, rng.choice([0, 1, 2, 5, 9, 0xFFFFFFFF, 3])), (S + 0x138, 0x11111111), (S + 0x13C, 0x22222222)]
    for k, t in enumerate(ts):
        p += [(t + 4, pr[k]), (t + 0x38, ts[k + 1] if k + 1 < n else 0), (t + 0x3C, ts[k - 1] if k else 0)]
    first = ts[0] if n else 0
    last = ts[-1] if n else 0
    p += [(0x80259EDC, first), (0x80259ED8, last), (0x80259EE0, rng.choice(ts) if n else 0x33333333)]
    return p
