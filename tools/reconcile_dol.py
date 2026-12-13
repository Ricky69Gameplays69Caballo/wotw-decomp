"""Reconcile DOL sections, object files, assembly slices, and recovered source."""
import glob
import json
import os
import re
from pathlib import Path

import sys
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from dol import Dol


def audit_dol():
    dol = Dol(ROOT / "baserom.dol")
    total_code = 0
    total_data = 0
    sections = []
    for s in dol.sections:
        sections.append({
            "kind": s["kind"],
            "slot": s["slot"],
            "address": s["address"],
            "address_hex": f"0x{s['address']:08x}",
            "size": s["size"],
            "size_hex": f"0x{s['size']:x}",
            "offset": s["offset"],
            "offset_hex": f"0x{s['offset']:x}",
        })
        if s["kind"] == "text":
            total_code += s["size"]
        else:
            total_data += s["size"]

    bss = {
        "address": dol.bss_address,
        "address_hex": f"0x{dol.bss_address:08x}",
        "size": dol.bss_size,
        "size_hex": f"0x{dol.bss_size:x}",
    }

    return {
        "sha1": dol.sha1,
        "file_size": len(dol.data),
        "total_code_bytes": total_code,
        "total_data_bytes": total_data,
        "bss": bss,
        "sections": sections,
    }


if __name__ == "__main__":
    res = audit_dol()
    print(json.dumps(res, indent=2))
