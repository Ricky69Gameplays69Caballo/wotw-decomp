"""Save annotated original RNG instructions locally; requires your own DOL."""
from pathlib import Path
from capstone import Cs, CS_ARCH_PPC, CS_MODE_32, CS_MODE_BIG_ENDIAN
from dol import Dol

ROOT = Path(__file__).resolve().parents[1]
FUNCTIONS = [
    (0x80004980, "DUN_sgenrand__FUi"),
    (0x800049d4, "func_800049D4"),
    (0x80004b70, "DUN_frand__Fv"),
    (0x80004bbc, "func_80004BBC"),
    (0x80004be0, "func_80004BE0"),
    (0x80004c18, "DUN_RandomNumber__Fii"),
    (0x80004d18, "end"),
]


def main():
    dol = Dol(ROOT / "baserom.dol")
    decoder = Cs(CS_ARCH_PPC, CS_MODE_32 | CS_MODE_BIG_ENDIAN)
    lines = [f"# Local disassembly; DOL SHA1 {dol.sha1}"]
    for (start, name), (end, _) in zip(FUNCTIONS, FUNCTIONS[1:]):
        lines.append(f"\n{name} @ {start:#010x}:")
        for instruction in decoder.disasm(dol.read(start, end - start), start):
            lines.append(f"  {instruction.address:08x}  {instruction.bytes.hex()}  "
                         f"{instruction.mnemonic} {instruction.op_str}")
    output = ROOT / "build/research/rng-original.dump"
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(output)


if __name__ == "__main__":
    main()
