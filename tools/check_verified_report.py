"""Check whether a native report still binds to this build, sources and assets."""
import argparse
import hashlib
import json
from pathlib import Path
from dol import Dol
from native_pc import validate_native_build
from ppc_harness import ROOT


def current_report(path, native):
    try:
        _, _, sha = validate_native_build(native)
        report = json.loads(path.read_text(encoding="utf-8"))
        if report.get("status") != "passed" or report.get("executable_sha256") != sha or report.get("dol_sha1") != Dol(ROOT/"baserom.dol").sha1:
            return False
        if not report.get("source_sha256") or not report.get("assets"):
            return False
        for base, bindings in ((ROOT, report["source_sha256"]), (ROOT/"game/assets/files", report["assets"])):
            for relative, expected in bindings.items():
                file = (base/relative).resolve()
                if base.resolve() not in file.parents or hashlib.sha256(file.read_bytes()).hexdigest() != expected:
                    return False
        return True
    except (OSError, ValueError, KeyError, TypeError):
        return False


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--report", type=Path, required=True)
    p.add_argument("--native-exe", type=Path, required=True)
    args = p.parse_args()
    raise SystemExit(0 if current_report(args.report, args.native_exe) else 1)
