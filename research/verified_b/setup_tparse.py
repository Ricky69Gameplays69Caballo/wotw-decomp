"""time-format parser tests: setup_mpar's streambuf / iterators (begin S+0x1810, end S+0x1818) with input that matches
the literal parts of a format at S+0x1100 (or not); a timepunct name area S+0x2000 (0x280 bytes of string records); tm
S+0x300; error word S+0x1828. args(rng): the format end."""
import importlib.util
import pathlib

_s = importlib.util.spec_from_file_location("setup_mpar", pathlib.Path(__file__).with_name("setup_mpar.py"))
setup_mpar = importlib.util.module_from_spec(_s)
_s.loader.exec_module(setup_mpar)

S0 = 0x81600000
FEND = [S0 + 0x1100]
FORMATS = ["%a %d/%m/%Y", "%H:%M:%S %p", "%b %j %y %A %B %I", "abc", "%%x", "%d", "%m", "%Y", "%p", "%q%e:", "a%a", "%B", "%S%M", "", "%A", "%C%c%t%A", "%Ka%z%A"]
INPUTS = ["abc", "a bc", "  ", "::", "/x", "ab", "x", ""]


def args(rng):
    return FEND[0]


def setup(rng, S):
    out = setup_mpar.setup(rng, S)
    f = rng.choice(FORMATS)
    fb = f.encode() + bytes(24)
    out += [(S + 0x1100 + k, int.from_bytes(fb[k:k + 4], "big")) for k in range(0, 24, 4)]
    FEND[0] = S + 0x1100 + len(f) - rng.choice([0, 0, 0, 1]) if f else S + 0x1100
    lit = "".join(ch for ch in f if ch not in "%") if rng.random() < 0.5 else rng.choice(INPUTS)
    data = lit.encode() + bytes(24)
    out += [(S + 0x1900 + k, int.from_bytes(data[k:k + 4], "big")) for k in range(0, 24, 4)]
    out += [(S + 0x1804, rng.choice([len(lit), rng.randint(0, 12), 12]))]
    out += [(S + 0x300 + k, rng.choice([rng.randint(-3, 40), rng.getrandbits(32)]) & 0xFFFFFFFF) for k in range(0, 0x24, 4)]
    out += [(S + 0x1828, rng.choice([0, 2, 4]))]
    return out
