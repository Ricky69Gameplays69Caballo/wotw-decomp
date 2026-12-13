"""float-text collector tests: setup_getint's streambuf / iterators / grouping (S+0x1000) with float-ish input, plus a
target string record S+0x1500 (storage S+0x1600, 0..3 characters used, room 2..40) and an ok word S+0x1020."""
import importlib.util
import pathlib

_s = importlib.util.spec_from_file_location("setup_getint", pathlib.Path(__file__).with_name("setup_getint.py"))
setup_getint = importlib.util.module_from_spec(_s)
_s.loader.exec_module(setup_getint)

INPUTS = ["+1.5", "-2", "12,345.6", "1,2,,3", "007e5", "", "-", "+", ",", "9" * 12, "1,234,567"]


def args(rng):
    return setup_getint.args(rng)


def setup(rng, S):
    out = setup_getint.setup(rng, S)
    src = rng.choice(INPUTS)
    data = src.encode() + bytes(16)
    out += [(S + 0x1900 + k, int.from_bytes(data[k:k + 4], "big")) for k in range(0, 16, 4)]
    out += [(S + 0x1804, rng.choice([len(src), rng.randint(0, 14)]))]
    used = rng.randint(0, 3)
    out += [(S + 0x1500, S + 0x1600), (S + 0x1504, S + 0x1600 + used), (S + 0x150C, S + 0x1600 + used + rng.choice([1, 1, 2, 40]))]
    return out
