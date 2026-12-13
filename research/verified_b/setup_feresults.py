"""Results screen tests (0x80027480 / 0x80027CE4): the screen vtable of setup_fescreenvt.py, 1..4 teams and 1..4
players (MGR+0x2D875 / +0x2D874), team scores (MGR+0x2C0) around the target B(MGR+0x2CA), team records whose first
player (S+0x10000 + k * 0x100) has character class 0..4 at +0xB386 and slot 0..4 at +0xB385, and the over / back
flags +0x24 / +0x20."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("setup_fescreenvt_base", Path(__file__).with_name("setup_fescreenvt.py"))
_base = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_base)


def setup(rng, S):
    C, M = S + 0x100, S + 0x8000
    p = _base.setup(rng, S)
    goal = rng.choice([1, 3, 5, 10])
    scores = bytes(rng.choice([0, 1, goal - 1, goal, goal + 1, 7]) & 0xFF for _ in range(8))
    p += [(M + 0x2C0, int.from_bytes(scores[:4], "big")), (M + 0x2C4, int.from_bytes(scores[4:], "big")),
          (M + 0x2C8, goal << 8), (M + 0x2D874, (rng.randrange(1, 5) << 24) | (rng.randrange(1, 5) << 16)),
          (C + 0x20, rng.choice([0, 0, 1])), (C + 0x24, rng.choice([0, 1]))]
    for k in range(4):
        pl = S + 0x10000 + k * 0x100
        p += [(M + 0x2D528 + k * 0x38, pl), (pl + 0xB384, (rng.randrange(5) << 8) | rng.randrange(5))]
    return p
