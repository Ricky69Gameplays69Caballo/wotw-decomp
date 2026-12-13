"""func_80008C34 tests: guard 0x800FC1F8 clear (mostly) or set; MGR = 0 or S+0x1000 with the volume pair behind
MGR+0x2D894 pointing at two random floats in S+0x200."""
import struct


def setup(rng, S):
    mgr = rng.choice([0, S + 0x1000, S + 0x1000])
    p = [(0x800FC1F8, rng.choice([0, 0, 0, 1])), (0x801A5B44, mgr)]
    if mgr:
        p += [(mgr + 0x510, rng.getrandbits(32)), (mgr + 0x2D894, S + 0x200)]
        for k in range(2):
            p.append((S + 0x200 + 4 * k, struct.unpack(">I", struct.pack(">f", rng.uniform(0.0, 1.5)))[0]))
    return p
