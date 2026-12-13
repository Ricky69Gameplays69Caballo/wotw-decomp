"""money digit collector tests: setup_getfloat's streambuf / iterators / string (S+0x1500, output record S+0x1580
-> +4 = S+0x1500) with money-like input, a ctype S+0x300 whose mask table (+0x14) is the real classic table 0x80192EB0
is not assumed -- a table S+0x2000 is built here (bit 4 for '0'..'9'), a grouping string S+0x1000 and ok word S+0x1020."""
import importlib.util
import pathlib

_s = importlib.util.spec_from_file_location("setup_getfloat", pathlib.Path(__file__).with_name("setup_getfloat.py"))
setup_getfloat = importlib.util.module_from_spec(_s)
_s.loader.exec_module(setup_getfloat)

INPUTS = ["12.34", "1,234.5", "7", "12", "x", "", "1.2.3", ".5", "1,,2", "99.999"]


def setup(rng, S):
    out = setup_getfloat.setup(rng, S)
    src = rng.choice(INPUTS)
    data = src.encode() + bytes(12)
    out += [(S + 0x1900 + k, int.from_bytes(data[k:k + 4], "big")) for k in range(0, 12, 4)]
    out += [(S + 0x1804, rng.choice([len(src), rng.randint(0, 8)]))]
    out += [(S + 0x1584, S + 0x1500), (S + 0x314, S + 0x2000)]
    out += [(S + 0x2000 + 4 * c, (4 if 0x30 <= c <= 0x39 else rng.choice([0, 8, 0x40]))) for c in range(256)]
    out += [(S + 0x1020, rng.choice([0, 1]))]
    return out
