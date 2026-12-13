"""Options screen init tests: screen S+0x100 with vtable +0x1C -> S+0x40000 (base setup slot +0x30 -> stub
0x800AE250, add-widget slot +0x38 -> stub 0x800B269C, random this-adjusts); MGR = S+0x48000, front end S+0x49000."""


def setup(rng, S):
    adj = lambda: rng.choice([0, 4, 0xFFFC]) << 16
    return [(S + 0x100 + 0x1C, S + 0x40000), (S + 0x40030, adj()), (S + 0x40034, 0x800AE250),
            (S + 0x40038, adj()), (S + 0x4003C, 0x800B269C), (0x801A5B44, S + 0x48000), (S + 0x48518, S + 0x49000)]
