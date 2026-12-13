"""Execute the original Fight Settings construction, entry and draw paths."""
import struct
from trace_frontend import FrontendTrace, label_bytes
from trace_fonts import FONT

FIGHT = 0x81270000
OFFSETS = [0x20] + [0xac + n * 0x90 for n in range(6)] + [0x40c]
CHAIN = [0, 7, 1, 2, 3, 4, 5, 6]
SETTINGS = [0x801a5c10, 0x801a5c14, 0x801a5c15, 0x801a5bf8, 0x801a5c00]
DEFAULT_SETTINGS = [90, 3, 1, 1, 1]


class FightTrace(FrontendTrace):
    def __init__(self):
        super().__init__()
        functions = {"menu_ctor": (0x80013f80, None), "button_ctor": (0x80010e88, None),
                     "footer_ctor": (0x800112e4, None), "fight_init": (0x8002229c, None),
                     "fight_entry": (0x80022034, None), "fight_render": (0x800143b4, None),
                     "fight_process": (0x8002260c, "gpr")}
        self.machine.functions.update(functions)
        self.machine.symbols.update({n: v[0] for n, v in functions.items()})
        self.cpu.mem_write(FIGHT - 16, b"\xa5" * 16 + bytes(0x598) + b"\x5a" * 16)
        self.machine.call("menu_ctor", FIGHT)
        self.cpu.mem_write(FIGHT + 0x1c, struct.pack(">I", 0x801910f0))
        self.machine.call("label_ctor", FIGHT + 0x20)
        for offset in OFFSETS[1:7]:
            self.machine.call("button_ctor", FIGHT + offset)
        self.machine.call("footer_ctor", FIGHT + 0x40c)
        self.set_settings(DEFAULT_SETTINGS)
        self.machine.call("fight_init", FIGHT)
        self.initial_fight = bytes(self.cpu.mem_read(FIGHT, 0x598))
        self.check_guards()
        nav = navigation_words(self.initial_fight)
        node, chain = nav[4], []
        while node != 0xffffffff:
            if node in chain or node >= 8:
                raise AssertionError("Unexpected original Fight Settings graph")
            chain.append(node); node = nav[7 + node * 6 + 4]
        if chain != CHAIN:
            raise AssertionError("Original Fight Settings chain changed")

    def set_settings(self, settings):
        for n, (address, value) in enumerate(zip(SETTINGS, settings)):
            self.cpu.mem_write(address, bytes([value & 255]) if n in (1, 2) else struct.pack(">I", value))

    def check_guards(self):
        if bytes(self.cpu.mem_read(FIGHT - 16, 16)) != b"\xa5" * 16 or bytes(self.cpu.mem_read(FIGHT + 0x598, 16)) != b"\x5a" * 16:
            raise AssertionError("Original Fight Settings exceeded its object")

    def records(self):
        data = self.initial_fight
        offsets = OFFSETS[:7] + [0x480, 0x50c]
        records = [self.read_label(data[o:o + 0x8c]) for o in offsets]
        for spec, o in zip(records, offsets):
            spec["pulse"] = bool(struct.unpack_from(">I", data, o + 0x54)[0])
            spec["alternate"] = struct.unpack_from(">I", data, o + 0x80)[0] == FONT + 0x2568
        return records

    def frame(self, selected=1, language=0, reset=False, alternate=False):
        if reset:
            self.cpu.mem_write(FONT, self.initial_font)
            self.cpu.mem_write(FIGHT, self.initial_fight)
            for a, data in self.phase.items():
                self.cpu.mem_write(a, data)
            self.cpu.mem_write(0x801a5bfc, struct.pack(">I", int(alternate)))
            self.set_settings(DEFAULT_SETTINGS)
            self.change_language(language)
            self.machine.call("fight_entry", FIGHT)
        for n, offset in enumerate(OFFSETS):
            self.cpu.mem_write(FIGHT + offset + 0x4c, struct.pack(">I", int(n == selected)))
        self.quads, self.decorations, self.draws = [], [], []
        self.machine.call("fight_render", FIGHT)
        self.check_guards()
        return self.draws.copy()


def navigation_words(data):
    def index(pointer):
        return 0xffffffff if not pointer else OFFSETS.index(pointer - FIGHT)
    nav = [index(v) for v in struct.unpack_from(">6I", data)] + [struct.unpack_from(">I", data, 24)[0]]
    for o in OFFSETS:
        visible, enabled, selected, blocked = struct.unpack_from(">4I", data, o + 0x44)
        nxt, prev = struct.unpack_from(">2I", data, o + 0x68)
        nav += [visible, enabled, blocked, selected, index(nxt), index(prev)]
    return nav + [1, 1, 0, 0, 0xffffffff, 0xffffffff] * 2


def fight_bytes(trace):
    payload = struct.pack(">67I", *navigation_words(trace.initial_fight))
    payload += b"".join(label_bytes(spec) for spec in trace.records())
    return b"WFS2" + struct.pack(">4I", 20 + len(payload), 9, 40, 268) + payload
