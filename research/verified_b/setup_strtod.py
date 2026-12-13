"""String-to-double tests: setup_mextract state (classic ctype stub -> S+0x300 with ' ' / '\\n' as spaces), a digit
buffer at S+0xA00 (values 0..9) and a number-like text at S+0xB00 (blanks, sign, digits with leading zeros, '.',
exponent with sign / blank and up to five digits, junk), the address of that text at S+0xC00 (as an SGI string
begin) and result slots at S+0xD00."""
import importlib.util
import pathlib

_s = importlib.util.spec_from_file_location("setup_mextract", pathlib.Path(__file__).with_name("setup_mextract.py"))
setup_mextract = importlib.util.module_from_spec(_s)
_s.loader.exec_module(setup_mextract)


def text(rng):
    s = rng.choice(["", " ", "  \n"]) + rng.choice(["", "+", "-"])
    s += "0" * rng.choice([0, 0, 1, 3])
    s += "".join(rng.choice("0123456789") for _ in range(rng.choice([0, 1, 3, 8, 17, 20, 40])))
    if rng.random() < 0.5:
        s += "." + "".join(rng.choice("0123456789") for _ in range(rng.choice([0, 2, 6, 25])))
    if rng.random() < 0.2:
        s += "."
    if rng.random() < 0.6:
        s += rng.choice("eE") + rng.choice(["", "+", "-", " "])
        s += "".join(rng.choice("0123456789") for _ in range(rng.choice([0, 1, 2, 3, 5])))
    s += rng.choice(["", "x", " 7"])
    return s.encode()[:0xF0] + b"\0"


def setup(rng, S):
    out = setup_mextract.setup(rng, S)
    d = bytes(rng.choice([0, 1, 5, 9, rng.randrange(10)]) for _ in range(0x40))
    out += [(S + 0xA00 + k, int.from_bytes(d[k:k + 4], "big")) for k in range(0, 0x40, 4)]
    t = text(rng) + bytes(0x100)
    out += [(S + 0xB00 + k, int.from_bytes(t[k:k + 4], "big")) for k in range(0, 0x100, 4)]
    out += [(S + 0xC00, S + 0xB00)]
    return out
