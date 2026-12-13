"""ARQ tests: requests R0..R5 at S+0x100 + k * 0x40 with random types (0 / 1), addresses and lengths around the
chunk size; the high and low queues (0x80259C58 / 0x80259C60, tails +4) hold 0..2 linked requests each; pending
requests / callbacks (0x80259C70..0x80259C7C) are empty or set (callbacks point at a stub, 0x800AE250); chunk size
0x80259C80 is 0x1000 or 0x400; S+0x400 is a fresh request for ARQPostRequest."""


def setup(rng, S):
    reqs = [S + 0x100 + k * 0x40 for k in range(6)]
    out = []
    for r in reqs + [S + 0x400]:
        out += [(r + 8, rng.choice([0, 1, 1, 0])), (r + 0x10, rng.getrandbits(32) & ~0x1F),
                (r + 0x14, rng.getrandbits(24) & ~0x1F), (r + 0x18, rng.choice([0x20, 0x400, 0x1000, 0x1020, 0x5000])),
                (r + 0x1C, 0x800AE250)]
    pool = list(reqs)

    def chain(head, tail):
        n = rng.choice([0, 0, 1, 2])
        items = [pool.pop() for _ in range(n)]
        for a, b in zip(items, items[1:] + [0]):
            out.append((a, b))
        out.append((head, items[0] if items else 0))
        out.append((tail, items[-1] if items else rng.choice([0, S + 0x7F0])))

    chain(0x80259C58, 0x80259C5C)
    chain(0x80259C60, 0x80259C64)
    for addr in (0x80259C70, 0x80259C74):
        out.append((addr, rng.choice([0, 0, pool[0] if pool else reqs[0]])))
    for addr in (0x80259C78, 0x80259C7C):
        out.append((addr, rng.choice([0, 0, 0x800AE250])))
    out += [(0x80259C80, rng.choice([0x1000, 0x400])), (0x80259C84, rng.choice([0, 1])), (0x80259618, 0x80180000)]
    return out
