"""Model viewer tick / render tests (0x80026914 / 0x80026BD4 / 0x80026E5C / 0x80026F14): setup_femodelviewer.py plus
the viewer's own scene (+0xAC -> S+0x7800: 0..3 models at S+0x7000) and table (+0xB0 -> S+0x7900: two lists of 0..3
records with frame limits near the counters +0xD4 / +0xB4), frame counter +0xF4 around the 30 / 65 / 85 frame marks,
alpha +0x104, model indices, finished flag, and front-end teams for the pad mask."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("setup_femodelviewer_base", Path(__file__).with_name("setup_femodelviewer.py"))
_base = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_base)


def setup(rng, S):
    C, FE = S + 0x100, S + 0x20000
    p = _base.setup(rng, S)
    p += [(C + 0xAC, S + 0x7800), (S + 0x7800, rng.randrange(4)), (S + 0x7808, S + 0x7000),
          (C + 0xB0, S + 0x7900), (S + 0x7900, rng.randrange(4)), (S + 0x7904, rng.randrange(4)),
          (S + 0x7908, S + 0x6000), (S + 0x7910, S + 0x6200),
          (C + 0xF4, rng.choice([0, 29, 30, 31, 50, 64, 65, 70, 84, 85, 86, 200])),
          (C + 0x104, rng.choice([0, 0x10, 0x7C, 0x7F, 0x80]) << 24), (C + 0x108, rng.choice([0, 0, 1])),
          (C + 0xF8, rng.randrange(3)), (C + 0xFC, rng.randrange(3)), (C + 0x100, rng.randrange(3))]
    for k in range(4):
        f = rng.randrange(10)
        p += [(C + 0xD4 + 4 * k, f), (C + 0xB4 + 4 * k, f), (S + 0x6000 + 0x20 * k + 8, f + rng.choice([0, 1, 2])),
              (S + 0x6200 + 0x20 * k + 8, f + rng.choice([0, 1, 2]))]
    blob = bytearray(rng.randrange(256) for _ in range(0x60))
    for t in range(4):
        blob[t * 0x17 + 3] = rng.randrange(4)
        for j in range(3):
            blob[t * 0x17 + j] = rng.choice([0, 1])
            blob[t * 0x17 + 0xE + j] = rng.randrange(8)
    blob[0x5C] = rng.randrange(5)
    p += [(FE + 0x560 + i, int.from_bytes(blob[i:i + 4], "big")) for i in range(0, 0x60, 4)]
    return p
