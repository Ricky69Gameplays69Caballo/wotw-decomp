"""Mode select tests (0x800270FC / 0x80027340 / 0x80027360): setup_femodelviewer2.py plus the focused control W(+0)
(+0x20, +0xB0 or elsewhere) and the mode byte +0xAC (0..7 / 0xFF)."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("setup_femodelviewer2_base", Path(__file__).with_name("setup_femodelviewer2.py"))
_base = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_base)


def setup(rng, S):
    C = S + 0x100
    p = _base.setup(rng, S)
    p += [(C, C + rng.choice([0x20, 0x20, 0xB0, 0x13C])), (C + 0xAC, rng.choice([0, 1, 2, 3, 4, 5, 6, 0xFF]) << 24)]
    return p
