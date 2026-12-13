"""DVD waiting-queue tests: the four queue heads at 0x801EF478 each hold 0..2 command blocks (S+0x100 + k * 0x40)
as proper circular lists; S+0x200 is a fresh block for pushes; S+0x300 is either linked as the only block of queue 2
or has a null prev / next (dequeue of an unqueued block)."""

Q = 0x801EF478


def setup(rng, S):
    out = []
    k = 0
    for i in range(4):
        head = Q + 8 * i
        if i == 2 and rng.random() < 0.5:
            nodes = [S + 0x300]
        else:
            nodes = []
            for _ in range(rng.choice([0, 0, 1, 2])):
                nodes.append(S + 0x100 + 0x40 * k)
                k += 1
        ring = [head] + nodes
        for j, n in enumerate(ring):
            out += [(n, ring[(j + 1) % len(ring)]), (n + 4, ring[j - 1])]
    if all(a != S + 0x300 for a, _ in out):
        out += [(S + 0x300, rng.choice([0, S + 0x100])), (S + 0x304, rng.choice([0, S + 0x140, 0]))]
    return out
