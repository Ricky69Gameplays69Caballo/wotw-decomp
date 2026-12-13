"""PAD status-decoding tests: setup_pad2 state plus a random 8-byte SI response at S+0x200, Type[] entries that are
sometimes WaveBird-style 0x0900xxxx, the sampling callback 0x80259BFC (0 or the stubbed 0x80091AEC) and the
recalibrated flag 0x80259C00."""
import importlib.util
import pathlib

_s = importlib.util.spec_from_file_location("setup_pad2", pathlib.Path(__file__).with_name("setup_pad2.py"))
setup_pad2 = importlib.util.module_from_spec(_s)
_s.loader.exec_module(setup_pad2)


def setup(rng, S):
    out = setup_pad2.setup(rng, S)
    out += [(S + 0x200, rng.getrandbits(32)), (S + 0x204, rng.getrandbits(32)),
            (0x80259BFC, rng.choice([0, 0x80091AEC])), (0x80259C00, rng.choice([0, 1]))]
    for c in range(4):
        out.append((0x801EF720 + c * 4, rng.choice([0x09000000 | rng.getrandbits(16), rng.getrandbits(32)])))
    return out
