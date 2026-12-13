"""Record direct-call dependencies from the verified DOL's startup and asset-loading code."""
import hashlib
import json
import re

from capstone import Cs, CS_ARCH_PPC, CS_MODE_32, CS_MODE_BIG_ENDIAN
from dol import Dol
from ppc_harness import ROOT


def symbol_index(dol):
    names = {}
    for source in sorted((ROOT / "asm").rglob("*.s")):
        pending = None
        for line in source.read_text(encoding="utf-8").splitlines():
            declaration = re.match(r"\s*\.global\s+(\S+)", line)
            if declaration:
                pending = declaration[1]
            instruction = re.match(r"/\* ([0-9A-Fa-f]{8}) [0-9A-Fa-f]{8}\s+((?:[0-9A-Fa-f]{2} ){3}[0-9A-Fa-f]{2}) \*/", line)
            if pending and instruction:
                address = int(instruction[1], 16)
                if dol.read(address, 4) != bytes.fromhex(instruction[2]):
                    raise ValueError(f"Assembly address/bytes disagree with DOL: {source}: {address:#x}")
                names[address] = pending
                pending = None
    # These routines reside in C++ inline-assembly files instead of asm/*.s.
    names.update({0x8000f110: "main_", 0x8000cdf4: "APP_Initialise__Fv",
                  0x80004980: "DUN_sgenrand__FUi",
                  0x80003508: "ResetAll__13CEventManager",
                  0x8000358c: "AttachEventHandler__13CEventManagerUiPFUiUiUi_v"})
    return names


def main():
    dol = Dol(ROOT / "baserom.dol")
    symbols = symbol_index(dol)
    decoder = Cs(CS_ARCH_PPC, CS_MODE_32 | CS_MODE_BIG_ENDIAN)
    roots = [0x8000f110, 0x8000cdf4, 0x8000d8d4, 0x8000d2b4,
             0x8000c440, 0x8000c36c, 0x8000c1dc, 0x8000c114, 0x800b269c, 0x800b2958]
    functions = []
    for start in roots:
        end = min(address for address in symbols if address > start)
        direct, indirect = [], []
        for instruction in decoder.disasm(dol.read(start, end - start), start):
            if instruction.mnemonic == "bl":
                target = int(instruction.op_str, 16)
                first = dol.read(target, 8)
                kind = "empty_stub" if first[:4] == bytes.fromhex("4e800020") else (
                    "return_zero_stub" if first == bytes.fromhex("386000004e800020") else "code")
                direct.append({"callsite": f"0x{instruction.address:08x}", "target": f"0x{target:08x}",
                               "symbol": symbols.get(target, f"func_{target:08X}"), "entry_kind": kind})
            elif instruction.mnemonic in ("blrl", "bctrl"):
                indirect.append(f"0x{instruction.address:08x}")
        functions.append({"symbol": symbols[start], "start": f"0x{start:08x}", "end": f"0x{end:08x}",
                          "direct_calls": direct, "indirect_callsites": indirect})
    main_calls = [call["target"] for call in functions[0]["direct_calls"]]
    if main_calls != ["0x80086bb8", "0x8000cdf4", "0x8000d8d4", "0x8000d2b4"]:
        raise AssertionError("Unexpected game entrypoint call sequence")
    if dol.read(0x800c71dc, 8) != bytes.fromhex("386000004e800020"):
        raise AssertionError("sceSifLoadModule is no longer a return-zero stub")
    addresses = [0x800f0dc0, 0x800f0df0, 0x800f0e1c, 0x800f0e48, 0x800f0e90]
    strings = [{"address": f"0x{address:08x}", "value": dol.read(address, 64).split(b"\0", 1)[0].decode("ascii")}
               for address in addresses]
    report = {"dol_sha1": dol.sha1, "functions": functions, "referenced_strings": strings,
              "sceSifLoadModule": {"address": "0x800c71dc", "bytes": "386000004e800020", "behavior": "return 0"},
              "source_sha256": {"tools/analyze_startup.py": hashlib.sha256((ROOT / "tools/analyze_startup.py").read_bytes()).hexdigest()},
              "limitation": "Static direct-call inventory; excludes indirect targets, transitively called code and execution order across branches"}
    output = ROOT / "build/research/startup.json"
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"Startup/asset inventory: {len(functions)} functions; {sum(len(f['direct_calls']) for f in functions)} direct callsites")
    print(output)


if __name__ == "__main__":
    main()
