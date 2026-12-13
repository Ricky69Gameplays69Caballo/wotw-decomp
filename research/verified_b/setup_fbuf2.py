"""basic_filebuf<char> tests, part 2: setup_fbuf state plus codecvt::in (vtable slot +0x18, stub 0x80091C04) and
always_noconv (slot +0x30, stub 0x80091D44) entries, and get/put records for the constructor at S+0x100+8 / +0x68."""
import importlib.util
import pathlib

_s = importlib.util.spec_from_file_location("setup_fbuf", pathlib.Path(__file__).with_name("setup_fbuf.py"))
setup_fbuf = importlib.util.module_from_spec(_s)
_s.loader.exec_module(setup_fbuf)


def setup(rng, S):
    out = setup_fbuf.setup(rng, S)
    out += [(S + 0x558, (rng.choice([0, 4, -4]) & 0xFFFF) << 16), (S + 0x55C, 0x80091C04),
            (S + 0x570, (rng.choice([0, 4, -4]) & 0xFFFF) << 16), (S + 0x574, 0x80091D44),
            (S + 0x100 + 0x124, rng.choice([1, 2, 4])), (S + 0x100 + 0x128, rng.choice([1, 4, 0x10, 0x100])),
            (S + 0x100 + 0xF8, S + 0x6C0)]
    return out


def args(rng):
    return setup_fbuf.args(rng)
