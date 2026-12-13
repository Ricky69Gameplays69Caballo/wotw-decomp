"""Hand-written assembly routines: emit assembly source from the DOL bytes, assemble it again, and compare the bytes.

usage: asmcheck.py emit  NAME ADDR LEN OUT.S      -> writes OUT.S (mnemonics with labels, calls through func_XXXXXXXX symbols)
       asmcheck.py check OUT.S ADDR LEN           -> assembles OUT.S, links it at ADDR and compares the bytes with baserom.dol
Used for routines that are assembly in the original source (context switches, exception vectors, psq/spr code)."""
import re, subprocess, sys
from pathlib import Path
from capstone import Cs, CS_ARCH_PPC, CS_MODE_32, CS_MODE_BIG_ENDIAN
from dol import Dol
from ppc_harness import ROOT, load_default_tools

BRANCH = re.compile(r"^(b|bl|bt|bf|bdnz|bdz|bne|beq|blt|bgt|ble|bge|bdnzt|bdnzf|bdzt|bdzf|bso|bns|bc|bcl|bnl|bng|bnu|bun)([+-]?)(\s|$)")


def emit(name, addr, length, out):
    d = Dol(ROOT / "baserom.dol")
    md = Cs(CS_ARCH_PPC, CS_MODE_32 | CS_MODE_BIG_ENDIAN | getattr(__import__("capstone"), "CS_MODE_PS", 0))
    md.skipdata = True
    ins = list(md.disasm(d.read(addr, length), addr))
    targets = set()
    for i in ins:
        m = re.search(r"0x([0-9a-f]{8})\s*$", i.op_str)
        if i.mnemonic.startswith("b") and m and addr <= int(m.group(1), 16) < addr + length and i.mnemonic not in ("blr", "bctr", "blrl", "bctrl"):
            targets.add(int(m.group(1), 16))
    lines = ["#define " + ("r%d %d" % (n, n)) for n in range(32)] + ["#define " + ("f%d %d" % (n, n)) for n in range(32)] + ["#define " + ("cr%d %d" % (n, n)) for n in range(8)]
    lines += [".section .text.%s,\"ax\"" % name, ".globl %s" % name, "%s:" % name]
    for i in ins:
        if i.address in targets:
            lines.append(".L%08X:" % i.address)
        op = i.op_str
        m = re.search(r"0x([0-9a-f]{8})\s*$", op)
        if i.mnemonic.startswith("b") and m and i.mnemonic not in ("blr", "bctr", "blrl", "bctrl"):
            t = int(m.group(1), 16)
            op = op[:m.start()] + (".L%08X" % t if t in targets else "func_%08X" % t)
        w = int.from_bytes(bytes(i.bytes), "big") if len(i.bytes) == 4 else 0
        if i.mnemonic.startswith(("psq_", "ps_")):                 # Gekko paired-single: not known to the LLVM assembler, keep the encoding with the mnemonic as comment
            lines.append("    .long 0x%s   /* %s %s */" % (bytes(i.bytes).hex(), i.mnemonic, i.op_str))
        elif (w >> 26) == 16 and (w >> 21) & 1:    # bc with the old-style y (prediction) hint set: capstone drops it, keep the encoding (relative, so valid in place)
            lines.append("    .long 0x%08x   /* %s+ %s */" % (w, i.mnemonic, i.op_str))
        elif i.mnemonic == ".byte":
            lines.append("    .byte %s" % i.op_str)
        else:
            lines.append("    %s %s" % (i.mnemonic, op))
    Path(out).write_text("\n".join(lines) + "\n")
    return len(ins)


def check(src, addr, length):
    zig, linker = load_default_tools()
    src = Path(src).resolve()
    out = ROOT / "build/research"; out.mkdir(parents=True, exist_ok=True)
    stem = Path(src).stem
    obj, elf, ld = out / (stem + ".o"), out / (stem + "_asm.elf"), out / (stem + "_asm.ld")
    text = Path(src).read_text()
    syms = {m.group(0): m.group(1) for m in re.finditer(r"func_([0-9A-F]{8})", text)}
    defined = set(re.findall(r"^(func_[0-9A-F]{8}):", text, re.M))
    prov = "".join("  PROVIDE(%s = 0x%s);\n" % (s, a) for s, a in syms.items() if s not in defined)
    ld.write_text("SECTIONS {\n" + prov + "  . = 0x%X;\n  .text : { *(.text*) }\n}\n" % addr)
    import os
    env = os.environ.copy()
    for key in ("ZIG_GLOBAL_CACHE_DIR", "ZIG_LOCAL_CACHE_DIR"):
        cache = ROOT / "build" / ("diffcheck-" + key[4:9].lower())
        cache.mkdir(parents=True, exist_ok=True)
        env[key] = str(cache)
    subprocess.run([str(zig), "cc", "-target", "powerpc-freestanding-none", "-mcpu=750", "-c", "-x", "assembler-with-cpp", str(src), "-o", str(obj)],
                   cwd=ROOT, check=True, env=env)
    subprocess.run([str(linker), "-m", "elf32ppc", "-T", str(ld), str(obj), "-o", str(elf)], cwd=ROOT, check=True, stderr=subprocess.DEVNULL)
    from elftools.elf.elffile import ELFFile
    with open(elf, "rb") as f:
        img = ELFFile(f)
        sec = img.get_section_by_name(".text")
        got = sec.data()[:length]
    want = Dol(ROOT / "baserom.dol").read(addr, length)
    return got == want, len(got)


if __name__ == "__main__":
    if sys.argv[1] == "emit":
        print(emit(sys.argv[2], int(sys.argv[3], 16), int(sys.argv[4], 16), sys.argv[5]), "instructions")
    else:
        ok, n = check(sys.argv[2], int(sys.argv[3], 16), int(sys.argv[4], 16))
        print("MATCH" if ok else "DIFFERENT", n, "bytes")
        sys.exit(0 if ok else 1)


