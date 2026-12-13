"""_Rb_tree<unsigned, ...> tests: a tree object S+0x200 (header S+0x210, count) holding a complete, all-black tree of
0 / 1 / 3 / 7 / 15 nodes (in-order node i at S+0x400 + i*0x18) with sorted even keys, so odd probe keys are new and
even ones may exist; a value S+0x300 {key, mapped}. args(rng): the root (for _M_erase), the header or the leftmost
node, or null."""

S0 = 0x81600000
ROOT = [0]


def args(rng):
    return rng.choice([ROOT[0], ROOT[0], S0 + 0x210, S0 + 0x400, 0])


def setup(rng, S):
    n = rng.choice([0, 1, 3, 7, 15])
    keys = sorted(rng.sample(range(0, 200, 2), n))
    H = S + 0x210
    node = lambda i: S + 0x400 + i * 0x18
    out = [(S + 0x204, H), (S + 0x208, n)]

    def build(lo, hi, parent):
        if lo > hi:
            return 0
        m = (lo + hi) // 2
        a = node(m)
        l = build(lo, m - 1, a)
        r = build(m + 1, hi, a)
        out.extend([(a, 1), (a + 4, parent), (a + 8, l), (a + 0xC, r), (a + 0x10, keys[m]), (a + 0x14, rng.getrandbits(32))])
        return a
    root = build(0, n - 1, H)
    ROOT[0] = root
    out += [(H, 0), (H + 4, root), (H + 8, node(0) if n else H), (H + 0xC, node(n - 1) if n else H)]
    k = rng.choice(keys) if keys and rng.random() < 0.4 else rng.choice([rng.randrange(0, 202), 1, 199, 0xFFFFFFFF, 0])
    out += [(S + 0x300, k), (S + 0x304, rng.getrandbits(32))]
    out += [(S + 0x800 + i, rng.getrandbits(32)) for i in range(0, 0x18, 4)]
    return out
