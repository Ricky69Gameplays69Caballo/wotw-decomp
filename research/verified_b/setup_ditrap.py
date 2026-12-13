"""DI store-trap tests: context at S+0x100 (GPRs = pointers into S+0x3000.., SRR0 -> a random stw instruction at S+0x800),
DI registers preloaded with a command from the handled set (or an unknown one), random DIMAR / length (often 0), latched
error word and the 'commands pending' flag at 0x801ED3C0."""

OPS = [0x1200, 0xA800, 0xA800, 0xA800, 0xE000, 0xE100, 0xE200, 0xE300, 0xE401, 0xAB00, 0x1234, 0xE400]


def setup(rng, S):
    ctx = S + 0x100
    p = [(ctx + 4 * r, S + 0x3000 + 4 * rng.randrange(0x100)) for r in range(32)]
    ins = (36 << 26) | (rng.randrange(32) << 21) | (rng.randrange(32) << 16) | (rng.randrange(-0x100, 0x100) * 4 & 0xFFFF)
    p += [(S + 0x800, ins), (ctx + 0x198, S + 0x800)]
    for k in range(10):
        p.append((0xCC006000 + 4 * k, rng.getrandbits(32)))
    p.append((0xCC006008, (rng.choice(OPS) << 16) | rng.getrandbits(16)))
    p.append((0xCC00600C, rng.randrange(0x40)))
    p.append((0xCC006018, rng.choice([0, 0x20, rng.getrandbits(32)])))
    p.append((0xCC006020, 0x5A5A5A5A))
    p.append((0x801ED3C0, rng.choice([0, 1])))
    p.append((0x801ED400, rng.choice([0, 0x01020304, 0xFF00FF00])))
    p.append((0x801ED40C, S + 0x4000))
    return p
