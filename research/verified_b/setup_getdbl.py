"""double digit reader tests: setup_getint's grouping (S+0x1000) and output (S+0x1020, two words), text at S+0x1100
(digits, separators, huge numbers) with the cursor S+0x1200 -> start and the end pointer S+0x1204; an EH context
S+0x700 with a valid chain."""
import importlib.util
import pathlib

_s = importlib.util.spec_from_file_location("setup_getint", pathlib.Path(__file__).with_name("setup_getint.py"))
setup_getint = importlib.util.module_from_spec(_s)
_s.loader.exec_module(setup_getint)

INPUTS = ["12,345", "12345", "9" * 40, "1" + "0" * 30, "0", "1,2,,3", "ff", "x", "", "7.5", "123,45", "\xe9"]


def setup(rng, S):
    out = setup_getint.setup(rng, S)
    src = rng.choice(INPUTS).encode("latin-1")
    data = src + bytes(48)
    out += [(S + 0x1100 + k, int.from_bytes(data[k:k + 4], "big")) for k in range(0, 48, 4)]
    out += [(S + 0x1200, S + 0x1100), (S + 0x1204, S + 0x1100 + rng.choice([len(src), len(src), rng.randint(0, len(src))])),
            (S + 0x1024, rng.getrandbits(32)), (S + 0x704, S + 0x710), (S + 0x714, rng.getrandbits(32))]
    return out
