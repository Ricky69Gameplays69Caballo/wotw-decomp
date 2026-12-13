"""num_get do_get tests: setup_getbase plus a numpunct at ios +0x40 (S+0x280, vtable S+0x2C0 with thousands_sep in slot
+0x18 on a stub), a grouping string at ios +0x44, an output S+0x1020 and an error word S+0x1828."""
import importlib.util
import pathlib

_s = importlib.util.spec_from_file_location("setup_getbase", pathlib.Path(__file__).with_name("setup_getbase.py"))
setup_getbase = importlib.util.module_from_spec(_s)
_s.loader.exec_module(setup_getbase)


def setup(rng, S):
    out = setup_getbase.setup(rng, S)
    out += [(S + 0xA40, S + 0x280), (S + 0x28C, S + 0x2C0), (S + 0x2D8, rng.choice([0, 4]) << 16), (S + 0x2DC, 0x80091AEC),
            (S + 0xA44, S + 0x1040), (S + 0xA48, S + 0x1040 + rng.choice([0, 1])), (S + 0x1020, rng.getrandbits(32)),
            (S + 0x1828, rng.getrandbits(32))]
    return out
