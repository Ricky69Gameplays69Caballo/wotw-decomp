"""dvdfs tests: a small FST at S+0x1000 (root; SFX/ with A.GMF and LONGNAME.TXT; TYKE/TEX/ with X.BIN; a top-level
file) with its string table at S+0x1100, the dvdfs globals (FstStart 0x80259AA4, string table 0x80259AA8, entry
count 0x80259AAC, current directory 0x80259AB0 = 0 / 1 / 4, long-file-name flag 0x80259AB4) and test paths at
S+0x3000 + 0x40 * i, one of which args returns (relative, absolute, ".", "..", mixed case, missing, illegal 8.3)."""

S0 = 0x81600000
PATHS = [b"/SFX/A.GMF", b"sfx/a.gmf", b"/TYKE/TEX/X.BIN", b"../SFX", b"./SFX/A.GMF", b"/NOPE", b"", b"/", b"..",
         b".", b"/SFX/", b"/TYKE/TEX/../TEX/X.BIN", b"A B", b"/LONGNAMEX.TXT", b"/A.ABCD", b"/A.B.C", b"A.GMF",
         b"TEX/X.BIN", b"/ROOT.DAT", b"/SFX/A.GMF/", b"../..", b"/SFX/a.gm", b"/SFXX/A.GMF", b"ROOT.DATA"]
ENTRIES = [(1, "", 0, 8), (1, "SFX", 0, 4), (0, "A.GMF", 4, 0x20), (0, "LONGNAME.TXT", 1, 0x10),
           (1, "TYKE", 0, 7), (1, "TEX", 4, 7), (0, "X.BIN", 5, 0x40), (0, "ROOT.DAT", 0, 0x8)]   # file offsets double as valid entry numbers


def args(rng):
    return S0 + 0x3000 + 0x40 * rng.randrange(len(PATHS))


def setup(rng, S):
    mem = {}
    fst, strs = S + 0x1000, S + 0x1100
    pool = b""
    for i, (isdir, name, a, b) in enumerate(ENTRIES):
        off = len(pool)
        pool += name.encode() + b"\0"
        for k, v in enumerate(((isdir << 24) | off, a, b)):
            mem[fst + i * 12 + 4 * k] = v
    raw = bytearray(pool + b"\0" * (-len(pool) % 4))
    for k in range(0, len(raw), 4):
        mem[strs + k] = int.from_bytes(raw[k:k + 4], "big")
    for i, s in enumerate(PATHS):
        b = bytearray(s + b"\0" * (0x40 - len(s)))
        for k in range(0, 0x40, 4):
            mem[S + 0x3000 + 0x40 * i + k] = int.from_bytes(b[k:k + 4], "big")
    mem[0x80259AA4] = fst
    mem[0x80259AA8] = strs
    mem[0x80259AAC] = len(ENTRIES)
    mem[0x80259AB0] = rng.choice([0, 0, 1, 4, 5, 3])
    mem[0x80259AB4] = rng.choice([0, 0, 1])
    mem[0x80000038] = rng.choice([fst, 0])
    return sorted(mem.items())
