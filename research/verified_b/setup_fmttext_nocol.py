"""func_8000AFB4 tests without a caller colour (see setup_fmttext.py)."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("setup_fmttext_base", Path(__file__).with_name("setup_fmttext.py"))
_base = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_base)
_base.NO_COLOUR = True


def setup(rng, S):
    return _base.setup(rng, S)
