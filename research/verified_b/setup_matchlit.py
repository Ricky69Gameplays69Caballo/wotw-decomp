"""literal matcher tests: setup_mpar's streambuf / iterators with "true" / "false"-like input and the literal at
S+0x1100 (args(rng): its end, 0..5 characters)."""
import importlib.util
import pathlib

_s = importlib.util.spec_from_file_location("setup_mpar", pathlib.Path(__file__).with_name("setup_mpar.py"))
setup_mpar = importlib.util.module_from_spec(_s)
_s.loader.exec_module(setup_mpar)

S0 = 0x81600000
END = [S0 + 0x1100]


def args(rng):
    return END[0]


def setup(rng, S):
    out = setup_mpar.setup(rng, S)
    lit = rng.choice(["true", "false", "t", ""])
    src = rng.choice(["true", "tru", "false", "fals", "x", "", "truex"])
    END[0] = S + 0x1100 + len(lit)
    for base, txt in ((0x1100, lit), (0x1900, src)):
        d = txt.encode() + bytes(8)
        out += [(S + base + k, int.from_bytes(d[k:k + 4], "big")) for k in range(0, 8, 4)]
    out += [(S + 0x1804, rng.choice([len(src), rng.randint(0, 6)]))]
    return out
