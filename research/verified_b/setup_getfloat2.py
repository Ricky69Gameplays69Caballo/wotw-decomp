"""float text collection tests: setup_getfloat plus an ios S+0xA00 whose numpunct (+0x40) S+0x280 has decimal_point /
thousands_sep (vtable S+0x2C0 slots +0x10 / +0x18) on a stub and a grouping string at +0x44 (empty or one byte)."""
import importlib.util
import pathlib

_s = importlib.util.spec_from_file_location("setup_getfloat", pathlib.Path(__file__).with_name("setup_getfloat.py"))
setup_getfloat = importlib.util.module_from_spec(_s)
_s.loader.exec_module(setup_getfloat)

INPUTS = [".5", "e7", "E-3", "x", "", ".", "5", ",", "e"]


def setup(rng, S):
    out = setup_getfloat.setup(rng, S)
    src = rng.choice(INPUTS)
    data = src.encode() + bytes(8)
    out += [(S + 0x1900 + k, int.from_bytes(data[k:k + 4], "big")) for k in range(0, 8, 4)]
    out += [(S + 0x1804, rng.choice([len(src), rng.randint(0, 4)]))]
    out += [(S + 0xA40, S + 0x280), (S + 0x28C, S + 0x2C0), (S + 0x2D0, 0), (S + 0x2D4, 0x80091AEC), (S + 0x2D8, 0), (S + 0x2DC, 0x80091B68),
            (S + 0xA44, S + 0x1040), (S + 0xA48, S + 0x1040 + rng.choice([0, 1]))]
    return out
