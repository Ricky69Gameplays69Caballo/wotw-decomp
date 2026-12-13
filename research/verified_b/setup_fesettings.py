"""Settings screen tests (0x80022034 / 0x8002229C): the screen vtable of setup_fescreenvt.py with the one-argument
slot +0x30 moved to stub 0x80003108, and the settings (round time 60 / 90 / 120 / -1 / other, rounds 0..5, two
on/off options, colour scheme 0..3)."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("setup_fescreenvt_base", Path(__file__).with_name("setup_fescreenvt.py"))
_base = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_base)


def setup(rng, S):
    p = _base.setup(rng, S)
    p += [(S + 0x934, 0x80003108), (0x801A5C10, rng.choice([0x3C, 0x5A, 0x78, 0xFFFFFFFF, 7])),
          (0x801A5C14, (rng.choice([0, 1, 3, 5, 2]) << 24) | (rng.choice([0, 1, 2, 3]) << 16)),
          (0x801A5BF8, rng.choice([0, 1])), (0x801A5C00, rng.choice([0, 1]))]
    return p
