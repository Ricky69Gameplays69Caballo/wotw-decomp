"""integer extraction tests: setup_mpar's streambuf / iterators with numeric input (grouped, hex-looking, huge,
negative, malformed groups ...) and a grouping string record S+0x1000 (empty, or one / two group sizes at S+0x1040);
an output word S+0x1020."""
import importlib.util
import pathlib

_s = importlib.util.spec_from_file_location("setup_mpar", pathlib.Path(__file__).with_name("setup_mpar.py"))
setup_mpar = importlib.util.module_from_spec(_s)
_s.loader.exec_module(setup_mpar)

INPUTS = ["12,345", "12345", "999999999999", "2147483647", "2147483648", "4294967296", "0", "007", "-7", "1,2,,3", "1,234,567", "ff", "7FFFFFFF",
          "1a2b", "", ",", "12 34", "123,45", "9" * 15, "377", "80000000", "1\xe9", "\xe9"]


def args(rng):
    return setup_mpar.args(rng)


def setup(rng, S):
    out = setup_mpar.setup(rng, S)
    src = rng.choice(INPUTS)
    data = (src + rng.choice(["", "x", " "])).encode() + bytes(24)
    out += [(S + 0x1900 + k, int.from_bytes(data[k:k + 4], "big")) for k in range(0, 24, 4)]
    out += [(S + 0x1804, rng.choice([len(src), len(src) + 1, rng.randint(0, 20), 20]))]
    g = rng.choice([b"", b"", b"\x03", b"\x02\x03", b"\x01"])
    out += [(S + 0x1040, int.from_bytes((g + bytes(4))[:4], "big")), (S + 0x1000, S + 0x1040), (S + 0x1004, S + 0x1040 + len(g)),
            (S + 0x1020, rng.getrandbits(32)), (S + 0x704, S + 0x710), (S + 0x714, rng.getrandbits(32))]
    return out
