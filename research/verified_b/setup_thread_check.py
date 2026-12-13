"""Thread graph for OSCheckActiveThreads: setup_thread's graph plus a linked active-thread list and valid stack-end words."""
import importlib.util
import os

_p = os.path.join(os.path.dirname(__file__), "setup_thread.py")
_spec = importlib.util.spec_from_file_location("setup_thread_base", _p)
_base = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_base)


def setup(rng, S):
    p = _base.setup(rng, S)
    ts = [_base.thread(S, i) for i in range(4)]
    n = rng.choice([1, 2, 3, 4])
    act = ts[:n]
    for i, t in enumerate(act):
        p += [(t + 0x2FC, act[i + 1] if i + 1 < n else 0), (t + 0x300, act[i - 1] if i else 0)]
        if rng.random() < 0.05:
            p += [(t + 0x300, rng.choice(ts))]                       # occasionally corrupt a back link
    for i, t in enumerate(ts):
        w = S + 0x9000 + 0x10 * i
        p += [(t + 0x308, w), (w, rng.choice([0xDEADBABE, 0xDEADBABE, 0xDEADBABE, 0]))]
    p += [(0x800000DC, act[0]), (0x800000E0, act[-1])]
    return p
