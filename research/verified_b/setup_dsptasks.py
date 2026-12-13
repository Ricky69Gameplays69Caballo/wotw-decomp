"""DSP task-list tests: three tasks at S+0x1000/0x1100/0x1200 with random state, flags (bit 2 = cancel on yield), callbacks
(null or one of the stubbed fake routines at 0x80003100..0x8000310C), next / prev links; random current, first, last and rude
task and rude-pending flag (the task-kernel mail comes from the per-case list of the 0x800D09A0 stub)."""

T = [0x1000, 0x1100, 0x1200]


def setup(rng, S):
    ts = [S + t for t in T]
    p = []
    for t in ts:
        p.append((t + 0, rng.randrange(4)))
        p.append((t + 8, rng.choice([0, 2, 1, 3])))
        for off, cb in zip((0x28, 0x2C, 0x30, 0x34), (0x80003100, 0x80003104, 0x80003108, 0x8000310C)):
            p.append((t + off, rng.choice([0, cb])))
        p.append((t + 0x38, rng.choice([0, 0] + ts)))
        p.append((t + 0x3C, rng.choice([0] + ts)))
    p.append((0x80259EE0, rng.choice(ts)))
    p.append((0x80259EDC, rng.choice(ts)))
    p.append((0x80259ED8, rng.choice(ts)))
    p.append((0x80259ED0, rng.choice(ts + [0])))
    p.append((0x80259ECC, rng.choice([0, 0, 1])))
    return p
