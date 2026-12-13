"""basic_filebuf<char> seek tests: setup_fbuf3 state with file modes that include binary (4), a get record whose base
is at or after cur (so the consumed-byte compare stays short), internal buffer S+0x680 with 0 / 4 / 16 valid bytes
(some '\n'), mmap window 0 or S+0x700, a codecvt::length slot (vtable +0x38, stub 0x800916A8), a scratch new[] buffer
at S+0xB00 that sometimes mirrors the get area, an fpos argument at S+0x300."""
import importlib.util
import pathlib

_s = importlib.util.spec_from_file_location("setup_fbuf3", pathlib.Path(__file__).with_name("setup_fbuf3.py"))
setup_fbuf3 = importlib.util.module_from_spec(_s)
_s.loader.exec_module(setup_fbuf3)


def setup(rng, S):
    out = setup_fbuf3.setup(rng, S)
    self_ = S + 0x100
    cur = S + 0x900 + rng.choice([0, 1, 4])
    data = [rng.choice([0x0A, 0x41, rng.getrandbits(8)]) for _ in range(0x20)]
    out += [(self_ + 0xDC, rng.choice([0, 4, 8, 0xC, 0x1C, 0x18])), (self_ + 0xF4, S + 0x680),
            (self_ + 0x100, S + 0x680 + rng.choice([0, 4, 16])), (self_ + 0x10C, rng.choice([0, 0, S + 0x700])),
            (S + 0x400, cur), (S + 0x410, cur + rng.choice([0, 0, 1, 4, -4])),
            (S + 0x578, (rng.choice([0, 4]) & 0xFFFF) << 16), (S + 0x57C, 0x800916A8),
            (S + 0x704, S + 0x710), (S + 0x714, rng.getrandbits(32)),
            (S + 0x300, rng.choice([0xFFFFFFFF, 0, 0x40, rng.getrandbits(16)])), (S + 0x304, rng.getrandbits(32))]
    mirror = rng.random() < 0.5
    for k in range(0, 0x20, 4):
        w = int.from_bytes(bytes(data[k:k + 4]), "big")
        out.append((S + 0x680 + k, w))
        out.append((S + 0x900 + k, w))
        out.append((S + 0xB00 + k, w if mirror else rng.getrandbits(32)))
    return out


def args(rng):
    return setup_fbuf3.args(rng)
