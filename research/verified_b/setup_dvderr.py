"""DVD error-code tests: args draws drive error codes from the 18-entry table 0x80186588 (read from the DOL), the
0x100000..0x100008 range, the two special reset codes and random values, with random high (status) bytes."""
import struct, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from dol import Dol

_d = Dol(Path(__file__).resolve().parents[2] / "baserom.dol")
TAB = list(struct.unpack(">18I", _d.read(0x80186588, 72)))


def args(rng):
    low = rng.choice(TAB + [0x100000, 0x100004, 0x100008, 0x100009, 0xFFFFF, rng.getrandbits(24)])
    v = (rng.randrange(9) << 24) | (low & 0xFFFFFF)
    return rng.choice([v, v, 0x01234567, 0x01234568, low])


def setup(rng, S):
    return []
