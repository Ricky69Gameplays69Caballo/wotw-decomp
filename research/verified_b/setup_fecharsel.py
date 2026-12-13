"""Character select tests (0x80023990 / 0x80023B44): the screen vtable of setup_femainmenu.py, a pads object at
S+0x30000 (pad count +8 = 0..4), focused control W(+0) at a writable block, lock flag +0xA9C, grid positions /
scales (+0x4C .. +0x58 of every grid, some negative), and the two team boxes' vtables (+0x2460 / +0x271C ->
S+0xA00, slot +0x20 = stub 0x80003100)."""
import importlib.util
import struct
from pathlib import Path

_spec = importlib.util.spec_from_file_location("setup_femainmenu_base", Path(__file__).with_name("setup_femainmenu.py"))
_base = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_base)


def f32(v):
    return struct.unpack(">I", struct.pack(">f", v))[0]


def setup(rng, S):
    C, M = S + 0x100, S + 0x8000
    p = _base.setup(rng, S)
    p += [(M + 0x4FC, S + 0x30000), (S + 0x30008, rng.randrange(5)), (C, S + 0x5000),
          (C + 0xA9C, rng.choice([0, 1])), (S + 0xA20, rng.choice([0, 4]) << 16), (S + 0xA24, 0x80003100),
          (C + 0x2460, S + 0xA00), (C + 0x271C, S + 0xA00)]
    for t in range(2):
        for k in range(2):
            g = C + t * 0x11E0 + k * 0x8F0
            p += [(g + 0x4C, f32(rng.uniform(0, 600))), (g + 0x50, f32(rng.uniform(0, 400))),
                  (g + 0x54, f32(rng.uniform(-2, 2))), (g + 0x58, f32(rng.uniform(0, 2)))]
    return p
