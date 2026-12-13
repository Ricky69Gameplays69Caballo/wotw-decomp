"""num_put double tests: setup_nput2 plus decimal_point in the numpunct vtable (S+0x2C0, slot +0x10 on the same stub as
thousands_sep), random flags / precision words at ios +0 / +0x14, and an EH context S+0x700 with a valid chain."""
import importlib.util
import pathlib

_s = importlib.util.spec_from_file_location("setup_nput2", pathlib.Path(__file__).with_name("setup_nput2.py"))
setup_nput2 = importlib.util.module_from_spec(_s)
_s.loader.exec_module(setup_nput2)


def args(rng):
    return setup_nput2.args(rng)


def setup(rng, S):
    out = setup_nput2.setup(rng, S)
    out += [(S + 0x2D0, rng.choice([0, 8]) << 16), (S + 0x2D4, 0x80091AEC), (S + 0xA00, rng.getrandbits(32)), (S + 0xA14, rng.randint(0, 12)),
            (S + 0x704, S + 0x710), (S + 0x714, rng.getrandbits(32))]
    return out
