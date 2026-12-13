"""time_get / time_put tests: setup_timefmt's time facet (S+0x400, so the facet object is S+0x3EC) and tm (S+0x300),
plus a streambuf at S+0x100 (get record S+0x1800 -> data S+0x1900, put record S+0x1840 -> S+0x1A00, vtable S+0x5A0 with
underflow +0x40 / overflow +0x68 on stubs), istreambuf_iterators at S+0x1810 / S+0x1818, an ostreambuf_iterator at
S+0x1820, an error word at S+0x1828."""
import importlib.util
import pathlib

_s = importlib.util.spec_from_file_location("setup_timefmt", pathlib.Path(__file__).with_name("setup_timefmt.py"))
setup_timefmt = importlib.util.module_from_spec(_s)
_s.loader.exec_module(setup_timefmt)


def it(rng, S):
    return [rng.choice([S + 0x100, S + 0x100, 0]), (rng.choice([0x20, 0x31]) << 24) | (rng.choice([0, 1]) << 16) | (rng.choice([0, 1]) << 8)]


def setup(rng, S):
    out = setup_timefmt.setup(rng, S)
    out += [(S + 0x100, S + 0x1800), (S + 0x104, S + 0x1840), (S + 0x1D0, S + 0x5A0),
            (S + 0x5E0, 0), (S + 0x5E4, 0x80092930), (S + 0x608, 0), (S + 0x60C, 0x80092950),
            (S + 0x1800, S + 0x1900), (S + 0x1804, rng.choice([0xFFFFFFFF, 0, 2])), (S + 0x1814 - 0x14 + 0x14, 0),
            (S + 0x1840, S + 0x1A00), (S + 0x1848, rng.choice([0, 3, 0x40])), (S + 0x1854, rng.getrandbits(32)),
            (S + 0x1900, rng.getrandbits(32))]
    b, e = it(rng, S), it(rng, S)
    out += [(S + 0x1810, b[0]), (S + 0x1814, b[1]), (S + 0x1818, e[0]), (S + 0x181C, e[1]),
            (S + 0x1820, S + 0x100), (S + 0x1824, rng.choice([1, 1, 0])), (S + 0x1828, rng.choice([0, 2, 4]))]
    out += [(S + 0x3EC + 0x294, S + 0x1000), (S + 0x3EC + 0x298, S + 0x1010),
            (S + 0x3EC + 0x2A4, S + 0x1020), (S + 0x3EC + 0x2A8, S + 0x1030)]
    return out


def args(rng):
    return setup_timefmt.args(rng)
