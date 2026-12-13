"""money_put<char>::do_put tests: setup_mextract's facets (moneypunct S+0x200 / S+0x280 with vtable S+0x540, ctype
S+0x300 with digit / space masks and a widen stub) plus a pos_format slot +0x48 (stub 0x800916F0); an output
streambuf at S+0x100 whose put record S+0x480 points at S+0xB00 with 0..6 bytes of room and whose overflow slot +0x68
(vtable S+0x5A0) is a stub; the ostreambuf_iterator at S+0x320 (ok 0 / 1); ios S+0xA00 (flags: adjust 0 / 1 / 2 /
4, showbase or not; width +0x18 = 0..12); the digits string S+0x340 over S+0xD00 (optional '-', digits, junk)."""
import importlib.util
import pathlib

_s = importlib.util.spec_from_file_location("setup_mextract", pathlib.Path(__file__).with_name("setup_mextract.py"))
setup_mextract = importlib.util.module_from_spec(_s)
_s.loader.exec_module(setup_mextract)


def setup(rng, S):
    out = setup_mextract.setup(rng, S)
    out += [(S + 0x540 + 0x48, (rng.choice([0, 4]) & 0xFFFF) << 16), (S + 0x544 + 0x48, 0x800916F0),
            (S + 0x104, S + 0x480), (S + 0x5A0 + 0x68, 0), (S + 0x5A4 + 0x68, 0x80092950),
            (S + 0x480, S + 0xB00), (S + 0x488, rng.choice([0, 2, 6, 0xFFFFFFFF])), (S + 0x494, rng.getrandbits(32)),
            (S + 0x320, S + 0x100), (S + 0x324, rng.choice([1, 1, 0])),
            (S + 0xA00, rng.choice([0, 1, 2, 4]) | rng.choice([0, 0x200])), (S + 0xA18, rng.choice([0, 3, 8, 12]))]
    d = [rng.choice([0x2D, 0x31]), rng.choice([0x31, 0x32, 0x58]), 0x33, rng.choice([0x34, 0x58]), 0x35, 0x36, 0x58, 0]
    out += [(S + 0xD00, int.from_bytes(bytes(d[:4]), "big")), (S + 0xD04, int.from_bytes(bytes(d[4:]), "big")),
            (S + 0x340, S + 0xD00), (S + 0x344, S + 0xD00 + rng.choice([0, 1, 3, 6]))]
    return out
