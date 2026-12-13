"""Save the original event-manager instructions from the user's verified DOL."""
from capstone import Cs, CS_ARCH_PPC, CS_MODE_32, CS_MODE_BIG_ENDIAN
from dol import Dol
from ppc_harness import ROOT
from verify_events import FUNCTIONS


def main():
    dol = Dol(ROOT / "baserom.dol")
    decoder = Cs(CS_ARCH_PPC, CS_MODE_32 | CS_MODE_BIG_ENDIAN)
    entries = [(address, name) for name, (address, _) in FUNCTIONS.items()]
    entries.append((0x800037c0, "end"))
    lines = [f"# Local disassembly; DOL SHA1 {dol.sha1}"]
    for (start, name), (end, _) in zip(entries, entries[1:]):
        lines.append(f"\n{name} @ {start:#010x}:")
        for instruction in decoder.disasm(dol.read(start, end - start), start):
            lines.append(f"  {instruction.address:08x}  {instruction.bytes.hex()}  "
                         f"{instruction.mnemonic} {instruction.op_str}")
    output = ROOT / "build/research/events-original.dump"
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(output)


if __name__ == "__main__":
    main()
