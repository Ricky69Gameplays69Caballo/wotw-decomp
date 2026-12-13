"""PAD public-half tests: setup_pad state plus Initialized 0x80259BD8, __PADSpec 0x80259C04, __PADFixBits
0x80259A88, the MakeStatus pointer 0x80259604 (aimed at the stubbed 0x8009A0A8), the version pointer 0x802595F0,
a status / command buffer at S+0x100 (motor commands 0..3 at S+0x200)."""
import importlib.util
import pathlib

_s = importlib.util.spec_from_file_location("setup_pad", pathlib.Path(__file__).with_name("setup_pad.py"))
setup_pad = importlib.util.module_from_spec(_s)
_s.loader.exec_module(setup_pad)


def setup(rng, S):
    out = setup_pad.setup(rng, S)
    out += [(0x80259BD8, rng.choice([0, 0, 1])), (0x80259C04, rng.choice([0, 0, 1, 5])),
            (0x80259A88, rng.choice([0, 1])), (0x80259604, 0x8009A0A8), (0x802595F0, 0x80186000)]
    for off in range(0, 0x30, 4):
        out.append((S + 0x100 + off, rng.getrandbits(32)))
    for off in range(0, 0x10, 4):
        out.append((S + 0x200 + off, rng.choice([0, 1, 2, 3, rng.getrandbits(32)])))
    return out
