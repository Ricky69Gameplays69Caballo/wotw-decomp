"""Generic differential check: compile a candidate function and compare it with the DOL original.

usage: diffcheck.py SRC.cpp NAME ADDRESS ARGSPEC [--ret gpr|fpr|none] [--cases N] [--seed S]
ARGSPEC: comma separated: i (random int), s (small int 0..16), p (pointer into random scratch), f (float via fpr), z (zero)
Both versions run on a copy of the DOL image plus randomised scratch memory; return value, scratch memory and all DOL
data/bss memory written are compared. Callees run as the original DOL code in both runs.
"""
import hashlib, json, os, random, struct, subprocess, sys
from pathlib import Path
from unicorn.ppc_const import UC_PPC_REG_3, UC_PPC_REG_4, UC_PPC_REG_FPR1, UC_PPC_REG_FPR2
from dol import Dol
from ppc_harness import ROOT, PowerPCMachine, load_default_tools

SCRATCH, SCRATCH_SIZE = 0x81600000, 0x60000
COVER = None
STUBS = {}
NARGS = {}
FARGS = {}                                              # stub address -> number of float argument registers logged (f1..fN)
DUMPS = {}                                              # stub address -> [(arg register, byte count)] memory logged behind pointer arguments
CASE = [0]
SIDE = {}
FRET = {}                                               # stub address -> float results returned in f1
LASTMEM = {}
ALIAS_BACK = {}      # candidate-image address -> original address (filled from --alias NAME=ADDR,... and the tested function itself)
ORIGREGS = {}
SETUP = None
MMIO = None


def build(src, name, address, tag):
    zig, linker = load_default_tools()
    env = os.environ.copy()
    for key in ("ZIG_GLOBAL_CACHE_DIR", "ZIG_LOCAL_CACHE_DIR"):
        cache = ROOT / "build" / ("diffcheck-" + key[4:9].lower())
        cache.mkdir(parents=True, exist_ok=True)
        env[key] = str(cache)
    out = ROOT / "build/research"; out.mkdir(parents=True, exist_ok=True)
    obj, elf, ld = out / (tag + ".o"), out / (tag + ".elf"), out / (tag + ".ld")
    import re
    sources = [Path(src)]
    if "--extra" in sys.argv:
        sources += [Path(src).parent / n for n in sys.argv[sys.argv.index("--extra") + 1].split(",")]
    text = "".join(s.read_text(encoding="utf-8", errors="ignore") for s in sources)
    # any func_XXXXXXXX / asm_region_XXXXXXXX name that the sources use but do not define resolves to the original DOL address
    provide = "".join("  PROVIDE(%s = 0x%s);\n" % (m.group(0), m.group(2)) for m in
                      {m.group(0): m for m in re.finditer(r"\b(func_|asm_region_)([0-9A-F]{8})\b", text)}.values())
    provide += ("  PROVIDE(__divdi3 = 0x80086C70);\n  PROVIDE(__moddi3 = 0x80087234);\n  PROVIDE(__udivdi3 = 0x80087788);\n"
                "  PROVIDE(__umoddi3 = 0x80087C6C);\n")           # compiler runtime 64-bit division = the game's own CodeWarrior routines
    ld.write_text("SECTIONS {\n  /DISCARD/ : { *(.eh_frame*) }\n" + provide + "  . = 0x810C0000;\n  .text : { *(.text*) }\n  .data : { *(.data*) *(.rodata*) *(.sdata*) *(.sbss*) *(.bss*) }\n}\n")
    objs = []
    for i, s in enumerate(sources):
        o = out / ("%s_%d.o" % (tag, i))
        subprocess.run([str(zig), "c++", "-target", "powerpc-freestanding-none", "-O2", "-ffreestanding", "-fno-exceptions",
                        "-fno-rtti", "-fno-stack-protector", "-fno-strict-aliasing", ("-ffp-contract=on" if "--fma" in sys.argv else "-ffp-contract=off"), "-fno-vectorize", "-fno-slp-vectorize",
                        "-fno-pic", "-fno-builtin", "-nostdlib", "-I", str(s.parent), "-I", str(ROOT / "include"),
                        "-c", str(s), "-o", str(o)], cwd=ROOT, env=env, check=True)
        objs.append(str(o))
    subprocess.run([str(linker), "-m", "elf32ppc", "-T", str(ld), "-u", name, *objs, "-o", str(elf)], cwd=ROOT, check=True)
    return elf


def run(dol, elf, cand, name, address, kind, args, fargs, mem, pokes=()):
    m = PowerPCMachine(dol, {name: (address, "gpr" if kind == "gpr2" else (kind if kind != "none" else None))}, **({"elf": elf} if cand else {}))
    calls = []
    if MMIO is None:
        m.cpu.mem_map(0xCC000000, 0x10000)              # hardware register window (reads 0 until written)
    else:                                               # device model (--mmio file.py: class Device with read(addr,size) / write(addr,size,value)); accesses are logged and compared
        dev = MMIO.Device()
        dev.uc, dev.calls = m.cpu, calls                # optional hooks: a device model may touch memory (DMA) or log its own records
        _lv = getattr(dev, "logval", None)              # optional: logval(addr, size, value) -> what to log (e.g. mask stack addresses)
        def _rd(uc, off, size, ud):
            v = dev.read(0xCC000000 + off, size) & ((1 << (8 * size)) - 1)
            calls.append(("R", off, size, _lv(0xCC000000 + off, size, v) if _lv else v))
            return v
        def _wr(uc, off, size, val, ud):
            calls.append(("W", off, size, _lv(0xCC000000 + off, size, val) if _lv else val))
            dev.write(0xCC000000 + off, size, val)
        m.cpu.mmio_map(0xCC000000, 0x10000, _rd, None, _wr, None)
    if "--efb" in sys.argv:                             # embedded frame buffer window (GXPeek*/GXPoke*): reads hash the offset, every access is logged
        def _er(uc, off, size, ud):
            v = ((off * 0x9E3779B1) ^ (off >> 3)) & ((1 << (8 * size)) - 1)
            calls.append(("ER", off, size, v))
            return v
        def _ew(uc, off, size, val, ud):
            calls.append(("EW", off, size, val))
        m.cpu.mmio_map(0xC8000000, 0x400000, _er, None, _ew, None)
    if "--k1" in sys.argv:                              # uncached low-memory window 0xC0000000 (OSPhysicalToUncached globals): writes are logged, reads give 0
        def _kr(uc, off, size, ud):
            calls.append(("K1R", off, size))
            return 0
        def _kw(uc, off, size, val, ud):
            calls.append(("K1W", off, size, val))
        m.cpu.mmio_map(0xC0000000, 0x10000, _kr, None, _kw, None)
    m.cpu.mem_write(SCRATCH, mem)
    if "--lowmem" in sys.argv:                         # physical page 0 (code that reads OS globals through physical addresses)
        m.cpu.mem_map(0, 0x10000)
    for pa, pv in pokes:
        m.cpu.mem_write(pa, (pv & 0xFFFFFFFF).to_bytes(4, "big"))
    for i, f in enumerate(fargs):
        import struct as _s
        d = f if (isinstance(f, tuple) and f[0] == "d") else _s.unpack(">f", _s.pack(">f", f[1] if isinstance(f, tuple) else f))[0]
        if isinstance(f, tuple) and f[0] == "d": d = f[1]
        m.cpu.reg_write(UC_PPC_REG_FPR1 + i, _s.unpack(">Q", _s.pack(">d", d))[0])
    if "--cr1" in sys.argv:                             # variadic callee: odd cases set CR1[EQ] as a caller passing float arguments does
        m.initial_cr = 0x02000000 if CASE[0] & 1 else 0
    if not cand and COVER is not None:
        from unicorn import UC_HOOK_CODE
        lo, hi = address, address + COVER[0]
        m.cpu.hook_add(UC_HOOK_CODE, lambda cpu, pc, sz, ud: COVER[1].add(pc) if lo <= pc < hi else None)
    from unicorn.ppc_const import UC_PPC_REG_2, UC_PPC_REG_13
    from unicorn import UC_HOOK_CODE as _HC
    first = [True]
    def _sda(cpu, pc, sz, ud):                       # PowerPCMachine.call zeroes the registers; install the real SDA bases at entry
        if first[0]:
            first[0] = False
            cpu.reg_write(UC_PPC_REG_2, 0x802713A0); cpu.reg_write(UC_PPC_REG_13, 0x802613A0)
            if not cand:                                 # fragments entered with live registers (rNN=value); only the original needs them
                from unicorn.ppc_const import UC_PPC_REG_0
                for rn, rv in ORIGREGS.items():
                    cpu.reg_write(UC_PPC_REG_0 + rn, rv)
    m.cpu.hook_add(_HC, _sda)
    if STUBS:
        from unicorn.ppc_const import UC_PPC_REG_5, UC_PPC_REG_6, UC_PPC_REG_7, UC_PPC_REG_8, UC_PPC_REG_LR, UC_PPC_REG_PC
        for sa in STUBS:
            m.cpu.mem_write(sa, b"\x4e\x80\x00\x20")
        def _stub(cpu, pc, sz, ud):
            if pc in STUBS:
                regs = tuple(cpu.reg_read(UC_PPC_REG_3 + i_) for i_ in range(8))   # r3..r10 (@3.4.9.10 style lists may name r9 / r10)
                def _norm(v):
                    if 0x81FF0000 <= v < 0x82000000:    # stack addresses depend on the frame layout; log what they point to instead
                        if NARGS[pc] != "f":            # plain out/in-parameter on the stack: log the first byte it points at (alignment may differ)
                            return ("STK", bytes(cpu.mem_read(v, 1))[0])
                        nw = 4                          # printf-style callees get a va_list (4 words)
                        words = struct.unpack(">%dI" % nw, bytes(cpu.mem_read(v, 4 * nw)))
                        return ("STK",) + tuple("STK" if 0x81FF0000 <= w < 0x82000000 else w for w in words) if v % 4 == 0 else "STK"
                    return ALIAS_BACK.get(v, v)         # pointers to functions defined by the candidate are logged as the original function's address
                for k_side, (tgt, vals) in enumerate(SIDE.get(pc, ())):   # value list a/b/c: chosen per case
                    if isinstance(tgt, tuple) and tgt[0] == "*":     # *rN+OFF : store through the pointer held at rN+OFF (r1+8.. = stack arguments)
                        from unicorn.ppc_const import UC_PPC_REG_0 as _R0
                        tgt = int.from_bytes(bytes(cpu.mem_read((cpu.reg_read(_R0 + tgt[1]) + tgt[2]) & 0xFFFFFFFF, 4)), "big")
                        if not (0x80000000 <= tgt < 0x82000000): tgt = None
                    elif isinstance(tgt, tuple):
                        tgt = (regs[tgt[1] - 3] + tgt[2]) & 0xFFFFFFFF
                        if not (0x80000000 <= tgt < 0x82000000): tgt = None
                    if isinstance(vals, tuple) and len(vals) > 2 and regs[vals[2] - 3] != vals[3]:
                        tgt = None                              # conditional fill (#LEN?rK=V): only when argument register rK holds V
                    if tgt is not None and isinstance(vals, tuple):   # ("fill", n): n deterministic pseudo-random bytes (by case and call number)
                        seed = b"%d:%d:%d" % (CASE[0], pc, sum(1 for c_ in calls if c_[0] == pc)) + (b":%d" % k_side if k_side else b"")
                        blob = b"".join(hashlib.sha1(seed + (bytes([i]) if i < 256 else i.to_bytes(4, "big"))).digest() for i in range((vals[1] + 19) // 20))[:vals[1]]
                        cpu.mem_write(tgt, blob)
                    elif tgt is not None:
                        cpu.mem_write(tgt, vals[(CASE[0] * 5) % len(vals)].to_bytes(4, "big"))
                n_log = NARGS[pc]
                if n_log == "f":                        # printf-style: r3 = format string; log as many argument registers as the format has conversions
                    try:
                        raw = bytearray()
                        a_ = regs[0]
                        while len(raw) < 200:
                            b_ = bytes(cpu.mem_read(a_ + len(raw), 1))
                            if b_ == b"\0": break
                            raw += b_
                        fmt = bytes(raw).replace(b"%%", b"")
                        n_log = 1 + min(5, fmt.count(b"%"))
                    except Exception:
                        n_log = 1
                if isinstance(n_log, tuple):
                    calls.append((pc,) + tuple(_norm(regs[r_ - 3]) for r_ in n_log))
                else:
                    calls.append((pc,) + tuple(_norm(v) for v in regs[:n_log]))
                for r_, ln_, *off_ in DUMPS.get(pc, ()):   # memory blocks behind argument pointers (&rK+OFF:LEN adds OFF, e.g. stack arguments at r1+8)
                    from unicorn.ppc_const import UC_PPC_REG_3 as _R3
                    if isinstance(ln_, tuple):
                        ln_ = min(cpu.reg_read(_R3 + ln_[1] - 3), 0x200)
                    try:
                        calls[-1] = calls[-1] + (("MEM", r_, bytes(cpu.mem_read(cpu.reg_read(_R3 + r_ - 3) + (off_[0] if off_ else 0), ln_)) if ln_ else b""),)
                    except Exception:
                        calls[-1] = calls[-1] + (("MEM", r_, None),)
                if FARGS.get(pc):                       # float arguments: compare the FPR bit patterns
                    calls[-1] = calls[-1] + (("F",) + tuple(cpu.reg_read(UC_PPC_REG_FPR1 + i_) for i_ in range(FARGS[pc])),)
                if pc in FRET:                          # float result in f1 (addr...%v1/v2: chosen per case like an integer list)
                    fv_ = FRET[pc][(CASE[0] * 7 + (pc >> 2)) % len(FRET[pc])]
                    cpu.reg_write(UC_PPC_REG_FPR1, struct.unpack(">Q", struct.pack(">d", fv_))[0])
                rv = STUBS[pc]
                if os.environ.get("DC_TRACE"):
                    print("  [%s] stub %08X args=%s" % ("cand" if cand else "orig", pc, [hex(v) for v in regs[:6]]))
                if isinstance(rv, tuple):               # ("seq", values): result depends on how often this stub was called before in the run
                    n_before = sum(1 for c_ in calls if c_[0] == pc) - 1
                    cpu.reg_write(UC_PPC_REG_3, rv[1][min(n_before, len(rv[1]) - 1)])
                    return
                if isinstance(rv, list):               # per-case varying result: element chosen by case number and per-stub call count
                    cpu.reg_write(UC_PPC_REG_3, rv[(CASE[0] * 7 + (pc >> 2)) % len(rv)])      # fixed within a case: same value on every call of this stub
                    if os.environ.get("DC_TRACE"): print("     ->", hex(rv[(CASE[0] * 7 + (pc >> 2)) % len(rv)]), "r3 now", hex(cpu.reg_read(UC_PPC_REG_3)))
                    return
                if rv == "T":                           # free-running tick counter (OSGetTick style): +0x400 per call
                    cpu.reg_write(UC_PPC_REG_3, len(calls) * 0x400)
                    return
                if rv == "T64":                         # monotonic 64-bit time base in r3:r4 (OSGetTime style), step varies per case
                    t_ = len(calls) * ((CASE[0] % 8 + 1) * 0x80)
                    cpu.reg_write(UC_PPC_REG_3, (t_ >> 32) & 0xFFFFFFFF)
                    cpu.reg_write(UC_PPC_REG_4, t_ & 0xFFFFFFFF)
                    return
                cpu.reg_write(UC_PPC_REG_3, rv if rv is not None else ((len(calls) * 0x9E3779B1 >> 7) & 0x3))
                if rv is None:                         # 64-bit results (r3:r4): give the low word a varied value so time comparisons exercise both outcomes
                    cpu.reg_write(UC_PPC_REG_4, (len(calls) * 0x7F4A7C15 >> 3) & 0x3FFFFFFF)
        m.cpu.hook_add(_HC, _stub)
    try:
        if os.environ.get("DC_TRACE"):
            print("  [%s] pokes=%s" % ("cand" if cand else "orig", [(hex(a_), hex(v_)) for a_, v_ in pokes]))
        r = m.call(name, *args, instruction_budget=int(sys.argv[sys.argv.index("--budget") + 1]) if "--budget" in sys.argv else 100000)
        r4 = m.cpu.reg_read(UC_PPC_REG_4)
    except RuntimeError as e:
        if os.environ.get("DC_ERRORS"):
            from unicorn.ppc_const import UC_PPC_REG_LR as _LR
            print("  [%s] %s lr=%08X" % ("cand" if cand else "orig", e, m.cpu.reg_read(_LR)))
        return ("error", str(e).split(":")[-1][:60], tuple(calls)), b""
    state = bytes(m.cpu.mem_read(SCRATCH, SCRATCH_SIZE))
    if os.environ.get("DC_DIFFMEM"):
        LASTMEM["cand" if cand else "orig"] = state
        if cand and "orig" in LASTMEM:
            o_, c_ = LASTMEM["orig"], state
            d_ = [i for i in range(len(o_)) if o_[i] != c_[i]]
            if d_: print("  memory differs at %d bytes, first scratch+0x%X: orig=%s cand=%s" % (len(d_), d_[0], o_[d_[0]:d_[0] + 16].hex(), c_[d_[0]:d_[0] + 16].hex()))
    gl = b"".join(bytes(m.cpu.mem_read(s["address"], s["size"])) for s in dol.sections if s["address"] >= 0x80100000 and s["size"] < 0x400000)
    if "--stackptrs" in sys.argv:                       # pointers to stack locals stored into memory depend on the frame layout: mask them
        state, gl = mask_stack_words(state), mask_stack_words(gl)
    if kind == "fpr" and (r >> 52) & 0x7FF == 0x7FF and r & 0xFFFFFFFFFFFFF: r = 0x7FF8000000000000   # all NaNs compare equal
    return (r, r4 if kind == "gpr2" else 0, tuple(calls)), hashlib.sha1(state + gl).digest()


def mask_stack_words(blob):
    import array
    w = array.array("I", blob[: len(blob) & ~3])
    w.byteswap()
    w = array.array("I", (0x5354414B if 0x81FF0000 <= x < 0x82000000 else x for x in w))
    w.byteswap()
    return w.tobytes() + blob[len(blob) & ~3:]


def main():
    a = sys.argv[1:]
    src, name, address, spec = Path(a[0]).resolve(), a[1], int(a[2], 16), a[3]
    kind = a[a.index("--ret") + 1] if "--ret" in a else "gpr"
    cases = int(a[a.index("--cases") + 1]) if "--cases" in a else 300
    rng = random.Random(int(a[a.index("--seed") + 1]) if "--seed" in a else 1)
    elf = build(src, name, address, "dc_" + name)
    dol = Dol(ROOT / "baserom.dol")
    pokes = []
    if "--poke" in a:
        for item in a[a.index("--poke") + 1].split(","):
            k, v = item.split("=")
            pokes.append((int(k, 16), v))
    if "--stub" in a:                                   # addr[:ret],addr... ; callees replaced by `blr` and logged (ret omitted = pseudo-random 0..3)
        for item in a[a.index("--stub") + 1].split(","):
            item, _, fret = item.partition("%")            # addr...%1.5/-2 : the stub also returns these floats in f1
            if fret:
                FRET[int(item.split(":")[0].split("@")[0].split("!")[0].split("&")[0], 16)] = [float(x) for x in fret.split("/")]
            item, *sides = item.split("!")                 # addr[:ret][@nargs][!ADDR=VAL]... : the stub also stores the 32-bit VAL at ADDR when called (state change of the callee); repeatable
            item, *dumps = item.split("&")                 # addr...&rK:LEN : also log LEN bytes at the address in rK (structures built on the stack)
            if dumps:
                DUMPS[int(item.split(":")[0].split("@")[0], 16)] = [(int(d_[1:].split(":")[0].split("+")[0]), ("r", int(d_.split(":")[1][1:])) if d_.split(":")[1].startswith("r")
                                                                     else int(d_.split(":")[1], 16))
                                                                    + ((int(d_.split(":")[0].split("+")[1], 16),) if "+" in d_.split(":")[0] else ())
                                                                    for d_ in dumps]   # &rK:LEN, &rK:rN (length in rN), &rK+OFF:LEN
            for side in sides:
                sa, sv = side.split("=", 1)                 # ADDR=VAL, or rN=VAL: store at the address held in argument register rN (e.g. an out-parameter)
                SIDE.setdefault(int(item.split(":")[0].split("@")[0], 16), []).append(
                    (("*", int(sa[2:].split("+")[0]), int(sa.split("+")[1], 16) if "+" in sa else 0)   # *rN+OFF
                     if sa.startswith("*r") else
                     ("r", int(sa[1:].split("+")[0]), int(sa.split("+")[1], 16) if "+" in sa else 0)   # rN+OFF
                     if sa.startswith("r") else int(sa, 16),
                     (("fill", int(sv[1:].split("?")[0], 16)) + ((int(sv.split("?r")[1].split("=")[0]), int(side.split("?")[1].split("=")[1], 16)) if "?" in sv else ()))
                     if sv.startswith("#") else [int(x, 16) for x in sv.split("/")]))   # rN=#LEN[?rK=V] fills LEN bytes
            item, _, nargs = item.partition("@")           # addr[:ret][@nargs]  (nargs = how many argument registers are compared, default 6)
            nargs, _, fl_ = nargs.partition("+f")          # @n+fK: also compare float argument registers f1..fK
            k, _, v = item.partition(":")
            if fl_: FARGS[int(k, 16)] = int(fl_)
            STUBS[int(k, 16)] = ((v if v in ("T", "T64") else ("seq", [int(x, 16) for x in v[1:].split(".")]) if v.startswith("q") else   # qa.b.c : a, b, c, c, c ... by call number
                                  [int(x, 16) for x in v.split("/")] if "/" in v else int(v, 16)) if v else None)                  # a/b/c : cycle per case
            NARGS[int(k, 16)] = (("f" if nargs == "f" else tuple(int(x) for x in nargs.split(".")) if "." in nargs else int(nargs))
                                 if nargs else 6)          # @n first n arg registers, @3.5.6 explicit register list (skips an unused r4)
    if "--origregs" in a:                               # e.g. 31=801E4B20,30=81ffff00 (r30 = return target STOP for fragments that return through a saved LR)
        for item in a[a.index("--origregs") + 1].split(","):
            k, v = item.split("=")
            ORIGREGS[int(k)] = int(v, 16)
    global SETUP, MMIO
    if "--mmio" in a:
        import importlib.util
        spec2 = importlib.util.spec_from_file_location("dc_mmio", a[a.index("--mmio") + 1])
        MMIO = importlib.util.module_from_spec(spec2); spec2.loader.exec_module(MMIO)
    if "--setup" in a:
        import importlib.util
        spec_ = importlib.util.spec_from_file_location("dc_setup", a[a.index("--setup") + 1])
        SETUP = importlib.util.module_from_spec(spec_); spec_.loader.exec_module(SETUP)
    from elftools.elf.elffile import ELFFile
    with open(elf, "rb") as f_:                            # map the candidate's own function addresses back to the original addresses
        syms_ = {s.name: s["st_value"] for s in ELFFile(f_).get_section_by_name(".symtab").iter_symbols()}
    aliases = {name: address}
    if "--alias" in a:
        for item in a[a.index("--alias") + 1].split(","):
            k, v = item.split("=")
            aliases[k] = int(v, 16)
    for k, v in aliases.items():
        if k in syms_: ALIAS_BACK[syms_[k]] = v
    bad = errs = 0
    global COVER
    if "--size" in a: COVER = (int(a[a.index("--size") + 1], 16), set())
    for n in range(cases):
        CASE[0] = n
        if MMIO is not None and hasattr(MMIO, "case"): MMIO.case = n
        mem = rng.randbytes(SCRATCH_SIZE)
        if SETUP is not None:                                         # --setup file.py : def setup(rng, S) -> [(addr, value32)...] for structured memory
            extra_pokes = [(pa, pv) for pa, pv in SETUP.setup(rng, SCRATCH)]
        else:
            extra_pokes = []
        pk = [(pa, SCRATCH + int(v[1:], 16) if v.startswith("S") else (rng.getrandbits(32) & int(v[1:], 16)) if v.startswith("M")
               else int(rng.choice(v[1:].split("/")), 16) if v.startswith("C") else int(v, 16)) for pa, v in pokes] + extra_pokes   # S=scratch+off M=random&mask C=one of a/b/c
        args, fargs = [], []
        for c in spec.split(",") if spec else []:
            if c == "i": args.append(rng.choice([0, 1, 0xFFFFFFFF, rng.getrandbits(32), rng.getrandbits(8), rng.getrandbits(16)]))
            elif c == "s": args.append(rng.randrange(17))
            elif c == "m": k_ = rng.randrange(33); args.append(0 if k_ == 32 else (0x80000000 >> k_) | (rng.getrandbits(32) & (0x7FFFFFFF >> k_)))   # mask with a chosen number of leading zeros
            elif c == "p": args.append(SCRATCH + 0x100 + 16 * rng.randrange(0x3F0 // 4) * 4)
            elif c == "d": fargs.append(("d", rng.choice([0.0, -0.0, 1.0, -1.0, 0.5, 1.5, 2.5, -2.5, 10.0, 1e-300, 1e300, -1e300, 1e-320, 5e-324, 123456.789, -7.25,
                                                         3.141592653589793, float("inf"), float("-inf"), float("nan"), rng.uniform(-100, 100), rng.uniform(-1, 1),
                                                         rng.uniform(0, 1e6), rng.getrandbits(52) * 1e-10, struct.unpack(">d", rng.randbytes(8))[0]])))
            elif c == "r": fargs.append(rng.choice([rng.uniform(-0.7854, 0.7854), rng.uniform(-0.7, 0.7), rng.uniform(0.6744, 0.7854), rng.uniform(-0.7854, -0.6744),
                                                    rng.uniform(-1e-3, 1e-3), 0.0, -0.0, 1e-9, -1e-9, 0.6744, 0.78539]))      # kernel domain |x| <= pi/4
            elif c == "e": fargs.append(rng.choice([0.0, 0.0, rng.uniform(-1e-7, 1e-7), rng.uniform(-1e-9, 1e-9)]))                  # low part of a reduced argument
            elif c == "f": fargs.append(rng.choice([0.0, -0.0, 1.0, -1.0, 1e-10, -1e-10, 1e12, -1e12, 0.3, 0.9, 1.1, 2.0, 3.0, 1e30, float("inf"), float("-inf"), float("nan"),
                                     rng.uniform(-100, 100), rng.uniform(-3, 3), rng.uniform(-1e4, 1e4), rng.uniform(-1, 1)]))
            elif c.startswith("u"):                     # u<lo>:<hi> : mostly inside [lo, hi], sometimes its edges, just outside, or NaN
                lo_, hi_ = (float(x) for x in c[1:].split(":"))
                fargs.append(rng.choice([rng.uniform(lo_, hi_)] * 12 + [lo_, hi_, lo_ - (hi_ - lo_) * 0.01 - 1e-6, hi_ * 1.01 + 1e-6, float("nan")]))
            elif c.startswith("v"):                     # v<lo>:<hi> : signed decimal int in [lo, hi] (or one of its ends)
                lo_, hi_ = (int(x) for x in c[1:].split(":"))
                args.append(rng.choice([rng.randint(lo_, hi_)] * 6 + [lo_, hi_]) & 0xFFFFFFFF)
            elif c.startswith("S"): args.append(SCRATCH + int(c[1:], 16))
            elif c.startswith("="): args.append(int(c[1:], 16))
            elif c == "x": args.append(SETUP.args(rng) & 0xFFFFFFFF)   # x : integer argument drawn by the setup module's args(rng)
            else: args.append(0)
        o = run(dol, elf, False, name, address, kind, args, fargs, mem, pk)
        c = run(dol, elf, True, name, address, kind, args, fargs, mem, pk)
        errs += (o[0][0] == "error")
        if o[0][0] == "error" and os.environ.get("DC_ERRORS"):
            print("  original error in case %d: %s (after %d logged events)" % (n, o[0][1], len(o[0][2])))
        if o != c:
            bad += 1
            try:                                          # locate the first differing logged event
                lo_, lc_ = o[0][2], c[0][2]
                k = next((i for i in range(max(len(lo_), len(lc_))) if i >= len(lo_) or i >= len(lc_) or lo_[i] != lc_[i]), None)
                if k is not None:
                    print("first log difference at event %d: original=%s candidate=%s (events %d vs %d)" % (
                        k, lo_[k] if k < len(lo_) else None, lc_[k] if k < len(lc_) else None, len(lo_), len(lc_)))
            except Exception:
                pass
            print(json.dumps({"status": "mismatch", "args": [hex(x) for x in args], "fargs": fargs,
                              "original": [str(o[0])[:500], o[1].hex()[:8]], "candidate": [str(c[0])[:500], c[1].hex()[:8]]}))
            if bad >= 3: break
    print(json.dumps({"status": "passed" if not bad else "failed", "function": name, "cases": n + 1, "original_errors": errs,
                      "instructions_covered": (len(COVER[1]), COVER[0] // 4) if COVER else None}))
    if COVER and os.environ.get("DC_COVER_OUT"):         # covered original addresses, one hex per line
        Path(os.environ["DC_COVER_OUT"]).write_text("\n".join("%08X" % a_ for a_ in sorted(COVER[1])))
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()





