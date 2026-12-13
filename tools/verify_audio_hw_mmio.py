"""Differentially test deterministic ARAM/DSP register helpers."""
import hashlib
import json
import subprocess
from elftools.elf.elffile import ELFFile
from unicorn.ppc_const import UC_PPC_REG_LR
from unicorn import UC_HOOK_CODE

from dol import Dol
from ppc_harness import ROOT, PowerPCMachine, load_default_tools


FUNCTIONS = {
    "func_8007DB3C": (0x8007DB3C, "gpr"),
    "func_8007DB54": (0x8007DB54, None),
    "func_8007FAE0": (0x8007FAE0, None),
    "func_8007FB08": (0x8007FB08, None),
    "func_8007FB1C": (0x8007FB1C, "gpr"),
    "func_8007FB5C": (0x8007FB5C, None),
    "func_8007FBCC": (0x8007FBCC, None),
    "func_8007FB90": (0x8007FB90, "gpr"),
    "func_8007FCBC": (0x8007FCBC, None),
    "func_8007FD24": (0x8007FD24, None),
    "func_8007FD88": (0x8007FD88, None),
    "func_8007FDF8": (0x8007FDF8, None),
    "func_8007FE60": (0x8007FE60, None),
}
MMIO = 0xCC000000


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


class Harness:
    def __init__(self, dol, elf):
        self.original = PowerPCMachine(dol, FUNCTIONS, elf=elf, use_original_symbols=True)
        self.candidate = PowerPCMachine(dol, FUNCTIONS, elf=elf)
        for machine in (self.original, self.candidate):
            machine.cpu.mem_map(MMIO, 0x10000)
        self.dma_completions = [0, 0]
        self.dsp_response = [0, 0]
        self.dsp_response_sequences = [None, None]
        self.response_sequence_index = [0, 0]
        with (ROOT / "build/research/audio_hw_verification.elf").open("rb") as stream:
            symbols = ELFFile(stream).get_section_by_name(".symtab")
            candidate = {item.name: (item["st_value"], item["st_size"])
                         for item in symbols.iter_symbols() if item.name in ("func_8007FB1C", "func_8007FB90")}
        self.response_ranges = [
            [(0x8007FB1C, 0x8007FB5C), (0x8007FB90, 0x8007FBCC)],
            [(candidate["func_8007FB1C"][0], candidate["func_8007FB1C"][0] + candidate["func_8007FB1C"][1]),
             (candidate["func_8007FB90"][0], candidate["func_8007FB90"][0] + candidate["func_8007FB90"][1])],
        ]
        for index, machine in enumerate((self.original, self.candidate)):
            helper_entry = (FUNCTIONS["func_8007FB08"][0] if index == 0
                            else self.candidate.symbols["func_8007FB08"])

            def complete_dma(cpu, address, size, user_data, slot=index, entry=helper_entry):
                if address == entry:
                    caller = cpu.reg_read(UC_PPC_REG_LR)
                    if any(start <= caller < end for start, end in self.response_ranges[slot]):
                        sequence = self.dsp_response_sequences[slot]
                        if sequence is None:
                            response = self.dsp_response[slot]
                        else:
                            index = self.response_sequence_index[slot]
                            response = sequence[min(index, len(sequence) - 1)]
                            self.response_sequence_index[slot] += 1
                        cpu.mem_write(0xCC006838, response.to_bytes(4, "big"))
                    control = int.from_bytes(cpu.mem_read(0xCC006834, 4), "big")
                    if control & 1:
                        cpu.mem_write(0xCC006834, (control & ~1).to_bytes(4, "big"))
                        self.dma_completions[slot] += 1

            machine.cpu.hook_add(UC_HOOK_CODE, complete_dma)
        self.calls = {name: 0 for name in FUNCTIONS}

    def write_both(self, address, value):
        payload = int(value).to_bytes(4, "big")
        self.original.cpu.mem_write(address, payload)
        self.candidate.cpu.mem_write(address, payload)

    def compare(self, name, *args, memory=()):
        expected = self.original.call(name, *args)
        actual = self.candidate.call(name, *args)
        if expected != actual:
            raise AssertionError(f"{name} return mismatch: {expected!r} != {actual!r}")
        for address, size in memory:
            left = bytes(self.original.cpu.mem_read(address, size))
            right = bytes(self.candidate.cpu.mem_read(address, size))
            if left != right:
                raise AssertionError(f"{name} MMIO/RAM mismatch at {address:#x}: {left.hex()} != {right.hex()}")
        self.calls[name] += 1


def build_candidate():
    zig, linker = load_default_tools()
    source = ROOT / "research/audio_hw_candidates.cpp"
    obj = ROOT / "build/research/audio_hw_verification.o"
    elf = ROOT / "build/research/audio_hw_verification.elf"
    obj.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run([str(zig), "c++", "-target", "powerpc-freestanding-none", "-O2",
                    "-ffreestanding", "-fno-exceptions", "-fno-rtti", "-fno-stack-protector",
                    "-ffp-contract=off", "-fno-vectorize", "-fno-slp-vectorize", "-fno-pic",
                    "-nostdlib", "-I", str(ROOT / "include"), "-I", str(ROOT),
                    "-c", str(source), "-o", str(obj)], check=True)
    subprocess.run([str(linker), "-m", "elf32ppc", "-T",
                    str(ROOT / "research/audio_hw_verification.ld"), str(obj), "-o", str(elf)],
                   check=True)
    return obj, elf


def run():
    obj, elf = build_candidate()
    dol_path = ROOT / "baserom.dol"
    harness = Harness(Dol(dol_path), elf)

    # ARAM completion status reports only bits 0x04 and 0x10.
    for value in (0, 1, 4, 0x10, 0x14, 0xFFFFFFFF):
        harness.write_both(0xCC006000, value)
        harness.compare("func_8007DB3C")

    # The wait is reached with an already-set completion flag, then the helper
    # acknowledges precisely the observed bits in the MMIO test memory.
    for value in (4, 0x10, 0x14, 0xFFFFFFFF):
        harness.write_both(0xCC006000, value)
        harness.compare("func_8007DB54", 0xCC006000, memory=((0xCC006000, 4),))

    # DSP arm sequencing retains the selected status bits and final control;
    # the busy-wait helper is exercised with the busy bit already clear.
    for value in (0, 1, 4, 5, 0xFFFFFFFF):
        harness.write_both(0xCC006828, value)
        harness.compare("func_8007FAE0", memory=((0xCC006828, 4),))
    for value in (0, 2, 0x10, 0xFFFFFFFE):
        harness.write_both(0xCC006834, value)
        harness.compare("func_8007FB08", memory=((0xCC006834, 4),))

    # The GameCube clears the DSP busy bit after accepting each command.
    # The harness models completion at entry to the shared wait helper.
    for word in (0, 1, 0x12, 0xFF, 0xFFFFFFFF):
        harness.write_both(0xCC006834, 0)
        harness.compare("func_8007FB5C", word, memory=((0xCC006834, 4), (0xCC006838, 4)))
    for address in (0, 0x80000000, 0x12345678, 0xFFFFFFFF):
        harness.write_both(0xCC006834, 0)
        harness.compare("func_8007FBCC", address, memory=((0xCC006834, 4), (0xCC006838, 4)))
    for response in (0, 1, 0x12345678, 0xFFFFFFFF):
        harness.dsp_response[:] = [response, response]
        harness.write_both(0xCC006834, 0)
        harness.write_both(0xCC006838, 0xDEADBEEF)
        harness.compare("func_8007FB90", memory=((0xCC006834, 4), (0xCC006838, 4)))
    for response in (0, 1, 0x7F123456, 0xFFABCDEF):
        harness.dsp_response[:] = [response, response]
        harness.write_both(0xCC006834, 0)
        harness.write_both(0xCC006838, 0xDEADBEEF)
        harness.compare("func_8007FB1C", memory=((0xCC006834, 4), (0xCC006838, 4)))
    for sequence in ([0x01000000, 0x02000000], [0, 0x01000000, 0xFF000000, 0x20000000], [0x01000000, 0xFF000000, 0x04000000]):
        harness.dsp_response_sequences[:] = [sequence, sequence]
        harness.response_sequence_index[:] = [0, 0]
        for address, value in ((0xCC006828, 0), (0xCC00682C, 0), (0xCC006830, 0),
                               (0xCC006834, 0), (0xCC006838, 0)):
            harness.write_both(address, value)
        harness.compare("func_8007FCBC", 0x12345678, 0x89ABCDEF,
                        memory=tuple((address, 4) for address in
                                     (0xCC006828, 0xCC00682C, 0xCC006830,
                                      0xCC006834, 0xCC006838)))
        assert harness.response_sequence_index == [len(sequence), len(sequence)]
    for sequence in ([0x01000000, 0x02000000], [0, 0x01000000, 0xFF000000, 0x20000000], [0x01000000, 0xFF000000, 0x04000000]):
        harness.dsp_response_sequences[:] = [sequence, sequence]
        harness.response_sequence_index[:] = [0, 0]
        harness.write_both(0xCC006828, 0xFFFFFFFF)
        harness.write_both(0xCC006834, 0)
        harness.write_both(0xCC006838, 0)
        harness.compare("func_8007FD24", 0xA1B2C3D4,
                        memory=tuple((address, 4) for address in
                                     (0xCC006828, 0xCC006834, 0xCC006838)))
        assert harness.response_sequence_index == [len(sequence), len(sequence)]
    for name in ("func_8007FD88", "func_8007FDF8"):
        for sequence in ([0x01000000, 0x02000000], [0, 0x01000000, 0xFF000000, 0x20000000], [0x01000000, 0xFF000000, 0x04000000]):
            harness.dsp_response_sequences[:] = [sequence, sequence]
            harness.response_sequence_index[:] = [0, 0]
            for address, value in ((0xCC006828, 0xFFFFFFFF), (0xCC00682C, 0),
                                   (0xCC006830, 0), (0xCC006834, 0), (0xCC006838, 0)):
                harness.write_both(address, value)
            harness.compare(name, 0x12345678, 0x23456789,
                            memory=tuple((address, 4) for address in
                                         (0xCC006828, 0xCC00682C, 0xCC006830,
                                          0xCC006834, 0xCC006838)))
            assert harness.response_sequence_index == [len(sequence), len(sequence)]
    for flags, sequence in ((0, [0x01000000, 0x02000000]),
                            (1, [0, 0x01000000, 0x02000000]),
                            (3, [0x01000000, 0xFF000000, 0x02000000]),
                            (0x1C, [0x01000000, 0x02000000]),
                            (0x1F, [0, 0x01000000, 0xFF000000, 0x02000000]),
                            (0xFF, [0x01000000, 0x02000000])):
        harness.dsp_response_sequences[:] = [sequence, sequence]
        harness.response_sequence_index[:] = [0, 0]
        payload = b"".join(((i * 0x1020304 + 0xA1B2C3D4) & 0xFFFFFFFF).to_bytes(4, "big")
                           for i in range(8))
        for machine in (harness.original, harness.candidate):
            machine.cpu.mem_write(0x81610000, payload)
        for address, value in ((0xCC006828, 0xFFFFFFFF), (0xCC00682C, 0),
                               (0xCC006830, 0), (0xCC006834, 0), (0xCC006838, 0)):
            harness.write_both(address, value)
        harness.compare("func_8007FE60", 0x81610000, flags,
                        memory=tuple((address, 4) for address in
                                     (0xCC006828, 0xCC00682C, 0xCC006830,
                                      0xCC006834, 0xCC006838)))
        assert harness.response_sequence_index == [len(sequence), len(sequence)]
    assert harness.dma_completions[0] == harness.dma_completions[1] == 115

    input_paths = (
        "research/audio_hw_candidates.cpp",
        "research/audio_hw_verification.ld",
        "tools/verify_audio_hw_mmio.py",
        "tools/ppc_harness.py",
        "tools/dol.py",
    )
    report = {
        "status": "passed",
        "suite": "audio_hw_mmio",
        "per_function": harness.calls,
        "per_function_addresses": {name: address for name, (address, _) in FUNCTIONS.items()},
        "source_sha256": {path: sha256(ROOT / path) for path in input_paths},
        "elf_path": "build/research/audio_hw_verification.elf",
        "elf_sha256": sha256(elf),
        "object_sha256": sha256(obj),
        "dol_sha1": Dol(dol_path).sha1,
        "limits": "Finite status values are covered. DSP DMA busy-bit completion is modeled immediately at entry to the shared wait helper; actual device timing and asynchronous hardware transitions are not modeled.",
    }
    out = ROOT / "build/research/audio-hw-mmio-verification.json"
    out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    run()


