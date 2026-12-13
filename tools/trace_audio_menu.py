"""Execute the original Audio menu constructors, entry and rendering."""
import struct
from trace_frontend import FrontendTrace, label_bytes
from trace_fonts import FONT

AUDIO = 0x81270000
OFFSETS = [0x20, 0xac, 0x13c, 0x1cc, 0x25c]
CHAIN = [0, 4, 1, 2, 3]
SETTINGS = [0x801a5c08, 0x801a5c0c]  # Music, effects (float).
DEFAULT_SETTINGS = [0.8, 0.8]  # Preview fixture, not recovered boot defaults.


class AudioTrace(FrontendTrace):
    def __init__(self):
        super().__init__()
        functions = {"menu_ctor": (0x80013f80, None), "button_ctor": (0x80010e88, None),
                     "footer_ctor": (0x800112e4, None), "audio_init": (0x80022bdc, None),
                     "audio_entry": (0x80022b34, None), "audio_render": (0x800143b4, None),
                     "audio_process": (0x80022e38, "gpr")}
        self.machine.functions.update(functions)
        self.machine.symbols.update({n: v[0] for n, v in functions.items()})
        self.suffix_ids = list(self.dol.read(0x80173dac, 11))
        self.cpu.mem_write(AUDIO - 16, b"\xa5" * 16 + bytes(0x3e8) + b"\x5a" * 16)
        self.machine.call("menu_ctor", AUDIO)
        self.cpu.mem_write(AUDIO + 0x1c, struct.pack(">I", 0x80191088))
        self.machine.call("label_ctor", AUDIO + 0x20)
        for offset in OFFSETS[1:4]: self.machine.call("button_ctor", AUDIO + offset)
        self.machine.call("footer_ctor", AUDIO + 0x25c)
        self.cpu.mem_write(SETTINGS[0], struct.pack(">2f", *DEFAULT_SETTINGS))
        self.machine.call("audio_init", AUDIO)
        self.initial_audio = bytes(self.cpu.mem_read(AUDIO, 0x3e8)); self.check_guards()
        nav = navigation_words(self.initial_audio); node, chain = nav[4], []
        while node != 0xffffffff:
            if node in chain or node >= 5: raise AssertionError("Unexpected original Audio graph")
            chain.append(node); node = nav[7 + node * 6 + 4]
        if chain != CHAIN: raise AssertionError("Original Audio chain changed")

    def check_guards(self):
        if bytes(self.cpu.mem_read(AUDIO - 16, 16)) != b"\xa5" * 16 or bytes(self.cpu.mem_read(AUDIO + 0x3e8, 16)) != b"\x5a" * 16:
            raise AssertionError("Original Audio exceeded its object")

    def records(self):
        offsets = OFFSETS[:4] + [0x2d0, 0x35c]; data = self.initial_audio
        records = [self.read_label(data[o:o + 0x8c]) for o in offsets]
        for spec, offset in zip(records, offsets):
            spec["pulse"] = bool(struct.unpack_from(">I", data, offset + 0x54)[0])
            spec["alternate"] = struct.unpack_from(">I", data, offset + 0x80)[0] == FONT + 0x2568
        return records

    def frame(self, selected=1, language=0, reset=False, alternate=False, volumes=None):
        if reset:
            self.cpu.mem_write(FONT, self.initial_font); self.cpu.mem_write(AUDIO, self.initial_audio)
            for address, data in self.phase.items(): self.cpu.mem_write(address, data)
            self.cpu.mem_write(0x801a5bfc, struct.pack(">I", int(alternate)))
            self.cpu.mem_write(SETTINGS[0], struct.pack(">2f", *(volumes or DEFAULT_SETTINGS)))
            self.change_language(language); self.machine.call("audio_entry", AUDIO)
        for n, offset in enumerate(OFFSETS):
            self.cpu.mem_write(AUDIO + offset + 0x4c, struct.pack(">I", int(n == selected)))
        self.quads, self.decorations, self.draws = [], [], []
        self.machine.call("audio_render", AUDIO); self.check_guards()
        return self.draws.copy()


def navigation_words(data):
    def index(pointer): return 0xffffffff if not pointer else OFFSETS.index(pointer - AUDIO)
    nav = [index(v) for v in struct.unpack_from(">6I", data)] + [struct.unpack_from(">I", data, 24)[0]]
    for offset in OFFSETS:
        visible, enabled, selected, blocked = struct.unpack_from(">4I", data, offset + 0x44)
        nxt, prev = struct.unpack_from(">2I", data, offset + 0x68)
        nav += [visible, enabled, blocked, selected, index(nxt), index(prev)]
    return nav + [1, 1, 0, 0, 0xffffffff, 0xffffffff] * 5


def audio_bytes(trace):
    payload = struct.pack(">67I", *navigation_words(trace.initial_audio))
    payload += b"".join(label_bytes(spec) for spec in trace.records()) + bytes(trace.suffix_ids) + b"\0"
    return b"WAS2" + struct.pack(">4I", 20 + len(payload), 6, 40, 268) + payload
