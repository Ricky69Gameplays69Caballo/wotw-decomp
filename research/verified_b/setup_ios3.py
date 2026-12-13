"""basic_ios tests: setup_ios state plus a member string at S+0x100+0x44 {begin S+0xC00, end +0/3/8, end_of_storage
+4/8/0x20}, rdbuf (+0x5C) null or S+0x900, a facet at S+0x500 whose vtable S+0x540 has a string-returning slot +0x20
(stub 0x80092298), and source characters at S+0xA00."""
import importlib.util
import pathlib

_s = importlib.util.spec_from_file_location("setup_ios", pathlib.Path(__file__).with_name("setup_ios.py"))
setup_ios = importlib.util.module_from_spec(_s)
_s.loader.exec_module(setup_ios)


def setup(rng, S):
    out = setup_ios.setup(rng, S)
    s = S + 0x100
    out += [(s + 0x44, S + 0xC00), (s + 0x48, S + 0xC00 + rng.choice([0, 3, 8])),
            (s + 0x50, S + 0xC00 + rng.choice([4, 8, 0x20, 0x100])), (s + 0x5C, rng.choice([0, S + 0x900])),
            (S + 0x50C, S + 0x540), (S + 0x560, (rng.choice([0, 4]) & 0xFFFF) << 16), (S + 0x564, 0x80092298)]
    out += [(S + 0xA00 + k, rng.getrandbits(32)) for k in range(0, 0x40, 4)]
    out += [(S + 0xC00 + k, rng.getrandbits(32)) for k in range(0, 0x40, 4)]
    return out


def args(rng):
    return setup_ios.args(rng)
