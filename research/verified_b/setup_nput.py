"""num_put tests: setup_mput state plus the ios caches (ctype ios+0x3C -> S+0x300, numpunct ios+0x40 -> S+0x280) and
flags that sometimes carry boolalpha (0x100) and the internal adjustment (4)."""
import importlib.util
import pathlib

_s = importlib.util.spec_from_file_location("setup_mput", pathlib.Path(__file__).with_name("setup_mput.py"))
setup_mput = importlib.util.module_from_spec(_s)
_s.loader.exec_module(setup_mput)


def setup(rng, S):
    out = setup_mput.setup(rng, S)
    out += [(S + 0xA3C, S + 0x300), (S + 0xA40, S + 0x280),
            (S + 0xA00, rng.choice([0, 0x100, 0x104, 0x4, 0x1002, 0x4A]))]
    return out
