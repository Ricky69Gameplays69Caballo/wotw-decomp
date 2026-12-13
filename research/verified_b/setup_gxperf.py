"""GX perf-metric tests: setup_gx state plus the current perf0 (__GXData+0x59C, -1..0x24) and perf1 (+0x5A0, -1..0x17)
metrics and counter destinations at S+0x100 / S+0x104."""
import importlib.util
import pathlib

_s = importlib.util.spec_from_file_location("setup_gx", pathlib.Path(__file__).with_name("setup_gx.py"))
setup_gx = importlib.util.module_from_spec(_s)
_s.loader.exec_module(setup_gx)


def setup(rng, S):
    out = setup_gx.setup(rng, S)
    out += [(S + 0x1000, rng.choice([0, rng.getrandbits(32)])),
            (S + 0x1000 + 0x59C, rng.randrange(-1, 0x25) & 0xFFFFFFFF),
            (S + 0x1000 + 0x5A0, rng.randrange(-1, 0x18) & 0xFFFFFFFF)]
    return out
