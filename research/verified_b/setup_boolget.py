"""num_get::do_get(bool&) tests: setup_mextract state with ios flags that sometimes include boolalpha (0x100) and the
cached numpunct pointer ios+0x40 -> S+0x280 (truename / falsename slots on stubs)."""
import importlib.util
import pathlib

_s = importlib.util.spec_from_file_location("setup_mextract", pathlib.Path(__file__).with_name("setup_mextract.py"))
setup_mextract = importlib.util.module_from_spec(_s)
_s.loader.exec_module(setup_mextract)


def setup(rng, S):
    out = setup_mextract.setup(rng, S)
    out += [(S + 0xA00, rng.choice([0x100, 0x100, 0, 0x1108])), (S + 0xA40, S + 0x280)]
    return out
