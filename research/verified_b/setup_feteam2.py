"""Team setup screen tests (0x8001F108 / 0x8001F698 / 0x8001F840): screen at S+0x100 with its vtable (+0x1C ->
S+0x900, three-argument slot +0x50 = stub 0x80003104), the panel controls' vtables (+0x70 of +0x377C + i * 0x2BC and
+0x426C + i * 0x740 -> S+0xA00, slot +0x20 = stub 0x80003100), mode +0xAC 0..3, panel types 0..6 and teams 0..3,
MGR = S+0x8000 (fonts S+0x10000, front end S+0x20000), short texts at S+0x7000 / S+0x7100 for the text stub."""


def put_str(p, a, s):
    s = s + b"\0" + bytes(-(len(s) + 1) % 4)
    p += [(a + i, int.from_bytes(s[i:i + 4], "big")) for i in range(0, len(s), 4)]


def setup(rng, S):
    C, M, FE = S + 0x100, S + 0x8000, S + 0x20000
    p = [(0x801A5B44, M), (M + 0x514, S + 0x10000), (M + 0x518, FE), (FE + 0x5D0, rng.choice([0, 1])),
         (C + 0x1C, S + 0x900), (S + 0x950, rng.choice([0, 4]) << 16), (S + 0x954, 0x80003104),
         (S + 0xA20, rng.choice([0, 8]) << 16), (S + 0xA24, 0x80003100),
         (C + 0xAC, rng.choice([0, 1, 2, 2, 3]) << 24)]
    for i in range(4):
        p += [(C + 0x377C + i * 0x2BC + 0x70, S + 0xA00), (C + 0x426C + i * 0x740 + 0x70, S + 0xA00),
              (C + 0x2F28 + i * 0x90, rng.choice([0, 1, 2, 3, 4, 5, 6]) << 24),
              (C + 0x3398 + i * 0x90, rng.choice([0, 1, 0, 1, 2, 3]) << 24)]
    put_str(p, S + 0x7000, rng.choice([b"TEAMS", b"ONE\nTWO"]))
    put_str(p, S + 0x7100, b"PRESS A")
    return p
