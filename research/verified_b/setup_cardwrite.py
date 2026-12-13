"""func_80007E74 tests: ctx = S+0x100 (channel 0 / 1, slot records with serials from a small set so the owner check
both matches and mismatches), data = S+0x1000, state word 0x800FC1D0 = 0..5, a small current file size and a random
CARDStat at 0x80193480."""


def setup(rng, S):
    p = [(0x800FC1D0, rng.choice([0, 0, 1, 1, 2, 2, 3, 3, 4, 5])), (S + 0x104, rng.choice([0, 1])),
         (0x801934EC, rng.choice([2, 0x40, 0x200, 0x7FE])), (0x80193470, rng.getrandbits(32))]
    for o in range(0x48, 0x80, 4):
        p.append((S + 0x100 + o, rng.getrandbits(32)))
    for ch in range(2):
        rec = S + 0x100 + 0x48 + ch * 0x18
        p += [(rec + 0x10, rng.choice([0, 1])), (rec + 0x14, rng.choice([0, 2, 3]))]
    for o in range(0, 0x40, 4):
        p.append((0x80193480 + o, rng.getrandbits(32)))
    return p
