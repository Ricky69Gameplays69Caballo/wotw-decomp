"""Shared PowerPC compilation and execution for isolated differential research."""
import json
import subprocess
from pathlib import Path

from elftools.elf.elffile import ELFFile
from unicorn import Uc, UcError, UC_ARCH_PPC, UC_MODE_32, UC_MODE_BIG_ENDIAN
from unicorn.ppc_const import (UC_PPC_REG_0, UC_PPC_REG_1, UC_PPC_REG_3,
                               UC_PPC_REG_FPR1, UC_PPC_REG_LR, UC_PPC_REG_MSR,
                               UC_PPC_REG_PC, UC_PPC_REG_CR, UC_PPC_REG_CTR,
                               UC_PPC_REG_XER, UC_PPC_REG_FPSCR)

ROOT = Path(__file__).resolve().parents[1]
STOP, STACK = 0x81ffff00, 0x81fff000


def load_default_tools():
    cfg_path = ROOT / "tools/local/research-config.json"
    if cfg_path.exists():
        cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
        zig = Path(cfg["zig"]) if "zig" in cfg else None
        ld_lld = Path(cfg["ld_lld"]) if "ld_lld" in cfg else None
        return zig, ld_lld
    return None, None


def begin_report(path):
    # A compile/test failure must not leave an older "passed" report visible.
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps({"status": "not_verified",
                               "reason": "This run is in progress or did not complete successfully"},
                              indent=2) + "\n", encoding="utf-8")


class PowerPCMachine:
    def __init__(self, dol, functions, elf=None, use_original_symbols=False):
        # functions maps symbols to (original address, None/'gpr'/'fpr').
        self.functions = functions
        self.cpu = Uc(UC_ARCH_PPC, UC_MODE_32 | UC_MODE_BIG_ENDIAN)
        self.cpu.mem_map(0x80000000, 0x2000000)
        for section in dol.sections:
            self.cpu.mem_write(section["address"], dol.read(section["address"], section["size"]))
        self.symbols = {name: entry[0] for name, entry in functions.items()}
        if elf:
            with elf.open("rb") as file:
                image = ELFFile(file)
                for segment in image.iter_segments():
                    if segment["p_type"] == "PT_LOAD":
                        self.cpu.mem_write(segment["p_vaddr"], segment.data())
                symbols = image.get_section_by_name(".symtab")
                self.elf_symbols = {s.name: s["st_value"] for s in symbols.iter_symbols()}
            if not use_original_symbols:
                self.symbols = self.elf_symbols
                for name in functions:
                    if not 0x81000000 <= self.symbols.get(name, 0) < 0x81f00000:
                        raise ValueError(f"Missing or unexpected candidate symbol: {name}")

    def call(self, name, *args, instruction_budget=100000):
        for i in range(32):
            self.cpu.reg_write(UC_PPC_REG_0 + i, 0)
        self.cpu.reg_write(UC_PPC_REG_1, STACK)
        self.cpu.reg_write(UC_PPC_REG_LR, STOP)
        self.cpu.reg_write(UC_PPC_REG_MSR, 0x2000) # enable FPU
        for register in (UC_PPC_REG_CR, UC_PPC_REG_CTR, UC_PPC_REG_XER, UC_PPC_REG_FPSCR):
            self.cpu.reg_write(register, 0)
        self.cpu.reg_write(UC_PPC_REG_CR, getattr(self, "initial_cr", 0))   # e.g. CR1[EQ] for variadic calls with float args
        for i, value in enumerate(args[:8]):
            self.cpu.reg_write(UC_PPC_REG_3 + i, value & 0xffffffff)
        for i, value in enumerate(args[8:]):        # arguments past r10 go to the caller's parameter area at r1+8
            self.cpu.mem_write(STACK + 8 + 4 * i, (value & 0xffffffff).to_bytes(4, "big"))
        try:
            self.cpu.emu_start(self.symbols[name], STOP, count=instruction_budget)
        except UcError as error:
            raise RuntimeError(f"{name} stopped at {self.cpu.reg_read(UC_PPC_REG_PC):#x}: {error}") from error
        if self.cpu.reg_read(UC_PPC_REG_PC) != STOP:
            raise RuntimeError(f"{name}: instruction budget exhausted")
        kind = self.functions[name][1]
        if kind == "fpr":
            return self.cpu.reg_read(UC_PPC_REG_FPR1)
        if kind == "gpr":
            return self.cpu.reg_read(UC_PPC_REG_3)
        return None


def compile_cpp(zig, linker, module, extra_sources=()):
    """Compile the actual candidate source and link at its research addresses."""
    output = ROOT / "build/research" / (module + ".elf")
    output.parent.mkdir(parents=True, exist_ok=True)
    commands, objects = [], []
    for source in [ROOT / "research" / (module + ".cpp"), *extra_sources]:
        obj = output.parent / (source.stem + ".o")
        command = [str(zig), "c++", "-target", "powerpc-freestanding-none", "-O2",
                   "-ffreestanding", "-fno-exceptions", "-fno-rtti", "-fno-stack-protector",
                   "-ffp-contract=off", "-fno-vectorize", "-fno-slp-vectorize", "-fno-pic",
                   "-nostdlib", "-I", str(ROOT / "include"), "-I", str(ROOT),
                   "-c", str(source), "-o", str(obj)]
        subprocess.run(command, check=True)
        commands.append(command)
        objects.append(obj)
    command = [str(linker), "-m", "elf32ppc", "-T",
               str(ROOT / "research" / (module + ".ld")),
               *[str(obj) for obj in objects], "-o", str(output)]
    subprocess.run(command, check=True)
    commands.append(command)
    return output, commands
