"""Emit + byte-check hand-written assembly routines. usage: asmbatch.py ADDR:LEN:NAME ... ; results appended to research/verified_b/asm_ledger.txt"""
import sys
from pathlib import Path
from asmcheck import emit, check, ROOT

out = ROOT / "research/verified_b/asm"
out.mkdir(parents=True, exist_ok=True)
ledger = ROOT / "research/verified_b/asm_ledger.txt"
seen = set(ledger.read_text().split("\n")) if ledger.exists() else set()
for spec in sys.argv[1:]:
    a, l, name = spec.split(":")
    addr, length = int(a, 16), int(l, 16)
    path = out / ("%s_%08X.S" % (name, addr))
    emit(name, addr, length, path)
    ok, n = check(path, addr, length)
    print("%08X %-32s %s %d bytes" % (addr, name, "MATCH" if ok else "DIFFERENT", n), flush=True)
    if ok:
        line = "%08X %X %s" % (addr, length, name)
        if line not in seen:
            with ledger.open("a") as f:
                f.write(line + "\n")
