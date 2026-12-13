"""Particle allocator tests: effect state 0x801F7D64 (free list +0x14 -> S+0x1000, hint +0x24 0..15 or -1, active
emitters +0x20) and configuration (emitter limit 0x801888A8, particle count 0x801888AC 4..16); the free list holds
16 slots alternating used blocks and free runs whose run lengths count down to the next used slot."""


def setup(rng, S):
    count = rng.randrange(4, 17)
    used = [rng.random() < 0.35 for _ in range(16)]
    p = [(0x801F7D78, S + 0x1000), (0x801F7D88, rng.choice([0xFFFFFFFF, rng.randrange(16), rng.randrange(16), 0])),
         (0x801F7D84, rng.randrange(4)), (0x801888A8, rng.choice([1, 2, 4, 8])), (0x801888AC, count)]
    for k in range(16):
        run = 0
        if not used[k]:
            j = k
            while j < 16 and not used[j]:
                run, j = run + 1, j + 1
        if rng.random() < 0.1:
            run = rng.randrange(1, 20)          # a free run of 0 would never advance (loops forever in the original too)
        p.append((S + 0x1000 + 4 * k, ((1 if used[k] else 0) << 16) | run))
    return p
