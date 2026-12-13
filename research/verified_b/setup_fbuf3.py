"""basic_filebuf<char> tests, part 3: setup_fbuf2 state plus a put-area record (self+4 -> S+0x480, cur pointing into a
buffer at S+0xA00), the filebuf vtable (self+0xD0 -> S+0x5A0, overflow slot +0x68 stub 0x80091E94), codecvt
unshift / out slots (+0x20 stub 0x80092298, +0x10 stub 0x8009245C), and a get record whose base is either a buffer
start, the cur pointer itself or the pushback end self+0x12C."""
import importlib.util
import pathlib

_s = importlib.util.spec_from_file_location("setup_fbuf2", pathlib.Path(__file__).with_name("setup_fbuf2.py"))
setup_fbuf2 = importlib.util.module_from_spec(_s)
_s.loader.exec_module(setup_fbuf2)


def setup(rng, S):
    out = setup_fbuf2.setup(rng, S)
    self_ = S + 0x100
    cur = S + 0x900 + rng.choice([0, 1, 4])
    out += [(self_ + 4, S + 0x480), (S + 0x480, S + 0xA00 + rng.choice([0, 1, 8])), (self_ + 0xEC, rng.choice([S + 0xA00, S + 0xA00, 0])),
            (self_ + 0xD0, S + 0x5A0), (S + 0x5A0 + 0x68, (rng.choice([0, 4]) & 0xFFFF) << 16),
            (S + 0x5A0 + 0x6C, 0x80091E94),
            (S + 0x560, (rng.choice([0, 4]) & 0xFFFF) << 16), (S + 0x564, 0x80092298),
            (S + 0x550, (rng.choice([0, 4]) & 0xFFFF) << 16), (S + 0x554, 0x8009245C),
            (S + 0x400, cur), (S + 0x410, rng.choice([S + 0x900, cur, self_ + 0x12C])),
            (S + 0x8FC, rng.getrandbits(32)), (S + 0x900, rng.getrandbits(32)),
            (self_ + 0xDC, rng.choice([0, 8, 0x18, 0x10, 0x11, 0x19]))]
    e4 = bytearray(4)
    for k, (a, v) in enumerate(out):
        pass
    out.append((self_ + 0xE4, (rng.choice([0, 1]) << 24) | (rng.choice([0, 1]) << 16) | (rng.choice([0, 1]) << 8) | rng.choice([0, 1])))
    return out


def args(rng):
    return rng.choice([0xFFFFFFFF, 0x41, 0x141, rng.getrandbits(8)])
