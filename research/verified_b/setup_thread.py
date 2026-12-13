"""Structured OS thread graph: thread under test T (S+0x2000), neighbours in its queue, an owner thread O with mutex M, run queue / wait queue contents.

Thread record offsets (OSThread): state +0x2C8 (u16) attr +0x2CA, suspend +0x2CC, priority +0x2D0, base +0x2D4, queue +0x2DC, link next/prev +0x2E0/+0x2E4,
queueJoin +0x2E8/+0x2EC, mutex +0x2F0, queueMutex head/tail +0x2F4/+0x2F8, active next/prev +0x2FC/+0x300."""

RUNQ = 0x801ED6F8


def thread(S, idx):
    return S + 0x2000 + 0x400 * idx


def setup(rng, S):
    p = []
    T, N1, N2, O = thread(S, 0), thread(S, 1), thread(S, 2), thread(S, 3)
    W = S + 0x6000                      # a wait queue (head, tail)
    M = S + 0x7000                      # mutex: queue head/tail, owner thread +8, count, link next +0x10
    state = rng.choice([1, 1, 2, 4, 4, 3, 5, 0, 8])
    prio = rng.randrange(0, 32)
    base = rng.choice([prio, rng.randrange(0, 32)])
    suspend = rng.choice([0, 1, 1, 2, -1])
    in_run = state == 1
    q = (RUNQ + 8 * prio) if in_run else W
    members = [N1, T, N2] if rng.random() < 0.6 else [T]
    if rng.random() < 0.3 and len(members) == 3:
        members = [T, N1, N2]
    for t in (T, N1, N2, O):
        p += [(t + 0x2C8, (rng.choice([1, 4]) if t != T else state) << 16 | (0 if rng.random() < 0.5 else 1)),
              (t + 0x2CC, 0 if t != T else suspend & 0xFFFFFFFF), (t + 0x2D0, rng.randrange(0, 32) if t != T else prio),
              (t + 0x2D4, rng.randrange(0, 32) if t != T else base), (t + 0x2DC, q), (t + 0x2F0, 0),
              (t + 0x2F4, 0), (t + 0x2F8, 0), (t + 0x2E8, 0), (t + 0x2EC, 0), (t + 0x2FC, 0), (t + 0x300, 0), (t + 0x2E0, 0), (t + 0x2E4, 0)]
    if state == 4 or in_run:                                # link the members of the queue
        for i, t in enumerate(members):
            p += [(t + 0x2E0, members[i + 1] if i + 1 < len(members) else 0), (t + 0x2E4, members[i - 1] if i else 0)]
        p += [(q, members[0]), (q + 4, members[-1])]
    else:
        p += [(q, 0), (q + 4, 0)]
    if rng.random() < 0.5:                                  # T is blocked on a mutex owned by O; O's priority bookkeeping
        p += [(T + 0x2F0, M), (M, T), (M + 4, T), (M + 8, O), (M + 0xC, 1), (M + 0x10, 0), (O + 0x2F4, M), (O + 0x2F8, M)]
    if rng.random() < 0.4:                                  # T owns a mutex with waiters (affects the effective priority)
        M2 = S + 0x7100
        p += [(T + 0x2F4, M2), (T + 0x2F8, M2), (M2, N1), (M2 + 4, N1), (M2 + 8, T), (M2 + 0xC, 1), (M2 + 0x10, 0)]
    p += [(0x800000DC, T), (0x800000E0, T), (T + 0x2FC, 0), (T + 0x300, 0)]
    p += [(0x802613A0 - 0x7954, rng.choice([0, 1])), (0x802613A0 - 0x7958, rng.getrandbits(32))]
    return p
