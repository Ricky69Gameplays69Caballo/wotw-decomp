"""Main menu / name box tests (0x8002195C / 0x80021A6C / 0x80021E58): the screen vtable of setup_fescreenvt.py, the
focused item W(+0) among the menu items or elsewhere, cursor columns 0..3, front-end characters 0..5 / 8 / 9 and the
per-character name-unlock table at 0x801A5B4D + c * 6."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("setup_fescreenvt_base", Path(__file__).with_name("setup_fescreenvt.py"))
_base = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_base)


def setup(rng, S):
    C, FE = S + 0x100, S + 0x20000
    p = _base.setup(rng, S)
    p.append((C, C + rng.choice([0xAC, 0x13C, 0x1CC, 0x25C, 0x2EC, 0x37C, 0x40C, 0x49C, 0x20])))
    for i in range(4):
        p.append((C + 0x641C + 4 * i, rng.randrange(4)))
    for t in range(4):
        a = FE + 0x56B + t * 0x17
        p.append((a & ~3, rng.choice([0, 1, 2, 3, 4, 5, 8, 9]) << (8 * (3 - (a & 3)))))
    for c in range(10):
        a = 0x801A5B4D + c * 6
        p.append((a & ~3, rng.choice([0, 1, 2, 5]) << (8 * (3 - (a & 3)))))
    return p
