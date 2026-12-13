"""libstdc++ basic_file / static-init tests: EH context (stubbed __get_eh_context -> S+0x700) whose handler chain
record S+0x710 holds a random previous link; the node-allocated vector at 0x80245F40 (null or S+0x800 with capacity
0x20 / 0x80 / 0x81 / 0x200 bytes); a basic_file at S+0x100 with random fields and open / own flags 0 / 1; the default
buffer-size global SDA 0x80259968."""


def setup(rng, S):
    p = rng.choice([0, S + 0x800])
    out = [(S + 0x704, S + 0x710), (S + 0x714, rng.getrandbits(32)),
           (0x80245F40, p), (0x80245F4C, (p + rng.choice([0x20, 0x80, 0x81, 0x200])) if p else rng.getrandbits(32)),
           (0x80259968, rng.choice([0, 0x400])),
           (S + 0x100, rng.getrandbits(32)), (S + 0x104, rng.getrandbits(32)), (S + 0x108, rng.getrandbits(32)),
           (S + 0x10C, (rng.choice([0, 1]) << 24) | (rng.choice([0, 1]) << 16) | rng.getrandbits(16))]
    return out
