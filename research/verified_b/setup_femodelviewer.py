"""Model viewer tests (0x800266F8): the screen vtable of setup_fescreenvt.py, the alternate shader flag
W(0x801A5BFC), both front-end scenes (model array +8 -> S+0x7000) and animation tables (two lists of 0..3 records at
S+0x6000 / S+0x6200)."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("setup_fescreenvt_base", Path(__file__).with_name("setup_fescreenvt.py"))
_base = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_base)


def setup(rng, S):
    FE = S + 0x20000
    p = _base.setup(rng, S)
    p.append((0x801A5BFC, rng.choice([0, 1])))
    for scene in (0x498, 0x4C8):
        p.append((FE + scene + 8, S + 0x7000))
    for table in (0x4F8, 0x50C):
        p += [(FE + table, rng.randrange(4)), (FE + table + 4, rng.randrange(4)),
              (FE + table + 8, S + 0x6000), (FE + table + 0x10, S + 0x6200)]
    return p
