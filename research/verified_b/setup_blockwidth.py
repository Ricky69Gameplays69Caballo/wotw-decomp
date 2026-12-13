"""func_8000BE78 tests: the fonts of setup_fmttext.py with strings that also contain characters 0x80..0xFF and line
breaks."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("setup_fmttext_base", Path(__file__).with_name("setup_fmttext.py"))
_base = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_base)
_base.HIGH_CHARS = True


def setup(rng, S):
    return _base.setup(rng, S)
