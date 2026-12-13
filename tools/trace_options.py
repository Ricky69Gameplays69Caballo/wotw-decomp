"""Original Options construction, entry, rendering and input paths."""
import struct
from trace_frontend import FrontendTrace, label_bytes
from trace_fonts import FONT

OPTIONS = 0x81270000
OFFSETS = [0x20] + [0xac + n * 0x90 for n in range(8)] + [0x52c]
CHAIN = [0, 9, 1, 6, 2, 5, 4, 8]
FUNCTIONS = {"options_menu_ctor": (0x80013f80, None), "options_button_ctor": (0x80010e88, None),
             "options_footer_ctor": (0x800112e4, None), "options_init": (0x80021a6c, None),
             "options_entry": (0x80014460, None), "options_render": (0x800143b4, None),
             "options_process": (0x80021e58, "gpr")}


class OptionsTrace(FrontendTrace):
    def __init__(self):
        super().__init__()
        self.machine.functions.update(FUNCTIONS)
        self.machine.symbols.update({name: value[0] for name, value in FUNCTIONS.items()})
        self.cpu.mem_write(OPTIONS - 16, b"\xa5" * 16 + bytes(0x6b8) + b"\x5a" * 16)
        self.machine.call("options_menu_ctor", OPTIONS)
        self.cpu.mem_write(OPTIONS + 0x1c, struct.pack(">I", 0x80191158))
        self.machine.call("label_ctor", OPTIONS + 0x20)
        for offset in OFFSETS[1:9]:
            self.machine.call("options_button_ctor", OPTIONS + offset)
        self.machine.call("options_footer_ctor", OPTIONS + 0x52c)
        self.constructed = bytes(self.cpu.mem_read(OPTIONS, 0x6b8))
        self.machine.call("options_init", OPTIONS)
        self.initial_options = bytes(self.cpu.mem_read(OPTIONS, 0x6b8))
        self.machine.call("options_entry", OPTIONS)
        self.entered_options = bytes(self.cpu.mem_read(OPTIONS, 0x6b8))
        self.check_guards()
        node, chain = struct.unpack_from(">I", self.initial_options, 0x10)[0], []
        while node:
            offset = node - OPTIONS
            if offset not in OFFSETS or offset in chain:
                raise AssertionError("Unexpected original Options graph")
            chain.append(offset)
            node = struct.unpack_from(">I", self.initial_options, offset + 0x68)[0]
        if chain != [OFFSETS[n] for n in CHAIN]:
            raise AssertionError("Original Options graph changed")

    def check_guards(self):
        if bytes(self.cpu.mem_read(OPTIONS - 16, 16)) != b"\xa5" * 16 or bytes(self.cpu.mem_read(OPTIONS + 0x6b8, 16)) != b"\x5a" * 16:
            raise AssertionError("Original Options exceeded its object bounds")

    def records(self, entered=False):
        data = self.entered_options if entered else self.initial_options
        offsets = OFFSETS[:9] + [0x5a0, 0x62c]
        records = [self.read_label(data[o:o + 0x8c]) for o in offsets]
        for spec, o in zip(records, offsets):
            spec["pulse"] = bool(struct.unpack_from(">I", data, o + 0x54)[0])
            spec["alternate"] = struct.unpack_from(">I", data, o + 0x80)[0] == FONT + 0x2568
        return records

    def frame(self, selected=1, language=0, reset=False, alternate=False):
        if reset:
            self.cpu.mem_write(FONT, self.initial_font)
            self.cpu.mem_write(OPTIONS, self.entered_options)
            for a, data in self.phase.items():
                self.cpu.mem_write(a, data)
            self.cpu.mem_write(0x801a5bfc, struct.pack(">I", int(alternate)))
        self.change_language(language)
        for n, offset in enumerate(OFFSETS):
            self.cpu.mem_write(OPTIONS + offset + 0x4c, struct.pack(">I", int(n == selected)))
        self.quads, self.decorations, self.draws = [], [], []
        self.machine.call("options_render", OPTIONS)
        self.check_guards()
        return self.draws.copy()


def navigation_words(data):
    def index(pointer):
        return 0xffffffff if not pointer else OFFSETS.index(pointer - OPTIONS)
    nav = [index(v) for v in struct.unpack_from(">6I", data)] + [struct.unpack_from(">I", data, 24)[0]]
    for o in OFFSETS:
        visible, enabled, selected, blocked = struct.unpack_from(">4I", data, o + 0x44)
        nxt, previous = struct.unpack_from(">2I", data, o + 0x68)
        nav += [visible, enabled, blocked, selected, index(nxt), index(previous)]
    return nav


def options_bytes(trace):
    # Nine label/button records and two footer records; all game-derived bytes stay ignored.
    payload = struct.pack(">67I", *navigation_words(trace.entered_options))
    payload += b"".join(label_bytes(spec) for spec in trace.records(True))
    return b"WOP2" + struct.pack(">4I", 20 + len(payload), 11, 40, 268) + payload
