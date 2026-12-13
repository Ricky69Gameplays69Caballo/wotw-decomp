"""num_get prefix-scan tests: setup_mpar's streambuf / iterators with prefixed input ("+0x1f", "-077", "0", "0X", ...),
an ios S+0xA00 (flags with a random basefield) whose ctype (+0x3C) S+0x300 has a vtable S+0x340 with the real
do_widen(lo, hi, dst) 0x800D8858 in slot +0x38."""
import importlib.util
import pathlib

_s = importlib.util.spec_from_file_location("setup_mpar", pathlib.Path(__file__).with_name("setup_mpar.py"))
setup_mpar = importlib.util.module_from_spec(_s)
_s.loader.exec_module(setup_mpar)

INPUTS = ["+0x1f", "-0x1f", "-077", "+0", "0", "0X7", "0x", "x", "-", "+", "12", "-12", "0q", "00", ""]


def setup(rng, S):
    out = setup_mpar.setup(rng, S)
    src = rng.choice(INPUTS)
    data = src.encode() + bytes(12)
    out += [(S + 0x1900 + k, int.from_bytes(data[k:k + 4], "big")) for k in range(0, 12, 4)]
    out += [(S + 0x1804, rng.choice([len(src), len(src), rng.randint(0, 6)]))]
    out += [(S + 0xA00, rng.choice([0, 8, 0x10, 0x20, 0x18, 0x38]) | (rng.getrandbits(16) & ~0x38)), (S + 0xA3C, S + 0x300),
            (S + 0x30C, S + 0x340), (S + 0x378, 0), (S + 0x37C, 0x800D8858)]
    return out
