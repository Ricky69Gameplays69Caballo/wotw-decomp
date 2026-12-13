"""Differentially verify func_80082518 over signed float values."""
import hashlib
import json
import math
import struct
from pathlib import Path

from dol import Dol
from ppc_harness import ROOT
from verify_four_byte_routines import build_math_elf
from verify_player import PlayerMachine

FUNCTION = "func_80082518"
ADDRESS = 0x80082518
REPORT = ROOT / "build/research/math-float-sign-copy-verification.json"


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def f32_bits(value):
    return struct.unpack(">I", struct.pack(">f", value))[0]


def main():
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(json.dumps({"status": "not_verified"}, indent=2) + "\n")
    elf = build_math_elf()
    dol_path = ROOT / "baserom.dol"
    dol = Dol(dol_path)
    functions = {FUNCTION: (ADDRESS, "fpr")}
    original = PlayerMachine(dol, functions)
    candidate = PlayerMachine(dol, functions, elf=elf)
    magnitudes = (0.0, -0.0, 1.5, -2.25, float("inf"), float("-inf"))
    signs = (0.0, -0.0, 1.0, -1.0)
    results = []
    for magnitude in magnitudes:
        for sign in signs:
            left = original.call_ext(FUNCTION, fargs=(magnitude, sign))
            right = candidate.call_ext(FUNCTION, fargs=(magnitude, sign))
            if left != right:
                raise AssertionError(
                    f"{FUNCTION} mismatch for magnitude={magnitude!r}, sign={sign!r}: "
                    f"DOL={left:#010x}, candidate={right:#010x}")
            expected = f32_bits(math.copysign(abs(magnitude), sign))
            if left != expected:
                raise AssertionError(
                    f"{FUNCTION} unexpected result for magnitude={magnitude!r}, sign={sign!r}: "
                    f"got={left:#010x}, expected={expected:#010x}")
            results.append({"magnitude_bits": f"0x{f32_bits(magnitude):08X}",
                            "sign_bits": f"0x{f32_bits(sign):08X}",
                            "result_bits": f"0x{left:08X}"})
    report = {
        "status": "passed",
        "dol_sha1": dol.sha1,
        "source_sha256": {
            "baserom.dol": sha256(dol_path),
            "research/math_float_bits_candidates.cpp": sha256(ROOT / "research/math_float_bits_candidates.cpp"),
            "research/engine.ld": sha256(ROOT / "research/engine.ld"),
            "tools/verify_math_float_sign_copy.py": sha256(Path(__file__)),
            "tools/verify_four_byte_routines.py": sha256(ROOT / "tools/verify_four_byte_routines.py"),
            "tools/verify_player.py": sha256(ROOT / "tools/verify_player.py"),
            "tools/ppc_harness.py": sha256(ROOT / "tools/ppc_harness.py"),
            "tools/dol.py": sha256(ROOT / "tools/dol.py"),
        },
        "elf_path": "build/research/math_float_bits_candidates.elf",
        "elf_sha256": sha256(elf),
        "per_function": {FUNCTION: len(results)},
        "per_function_addresses": {FUNCTION: ADDRESS},
        "cases": results,
        "scope": "DOL and candidate raw float32 return bits agree for signed zero, finite signed magnitudes, and infinities across four sign sources",
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({"status": report["status"], "functions": report["per_function"],
                      "report": str(REPORT)}, indent=2))


if __name__ == "__main__":
    main()
