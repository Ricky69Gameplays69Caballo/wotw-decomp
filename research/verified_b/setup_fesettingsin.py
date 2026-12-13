"""Settings input / sound screen tests (0x8002260C / 0x80022B34 / 0x80022BDC): setup_fesettings.py plus the focused
option W(+0), the option index bytes (+0x138 0..3 / 0xFF, +0x1C8 / +0x258 0..2 / 0xFF, toggles 0..2) and the two
volumes (0 .. 1)."""
import importlib.util
import struct
from pathlib import Path

_spec = importlib.util.spec_from_file_location("setup_fesettings_base", Path(__file__).with_name("setup_fesettings.py"))
_base = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_base)


def f32(v):
    return struct.unpack(">I", struct.pack(">f", v))[0]


def setup(rng, S):
    C = S + 0x100
    p = _base.setup(rng, S)
    p += [(C, C + rng.choice([0xAC, 0x13C, 0x1CC, 0x25C, 0x2EC, 0x37C, 0x20])),
          (C + 0x138, rng.choice([0, 1, 2, 3, 0xFF, 4]) << 24), (C + 0x1C8, rng.choice([0, 1, 2, 0xFF, 3]) << 24),
          (C + 0x258, rng.choice([0, 1, 2, 0xFF, 3]) << 24), (C + 0x2E8, rng.choice([0, 1, 2]) << 24),
          (C + 0x378, rng.choice([0, 1, 2]) << 24), (0x801A5BF4, rng.choice([0, 1])),
          (0x801A5C08, f32(rng.choice([0.0, 0.25, 0.5, 0.75, 1.0, rng.random()]))),
          (0x801A5C0C, f32(rng.choice([0.0, 0.25, 0.5, 1.0, rng.random()])))]
    return p
