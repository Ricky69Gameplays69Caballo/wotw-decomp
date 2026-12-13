"""vfprintf tests. fp = S+0x100: string stream (flags 0x208, _p -> S+0x2000) or descriptor mode (flags 0 / 8, file 0..2);
fmt = S+0x300 from a table covering every conversion, flag, width / precision form and length modifier; ap = S+0x400:
gpr / fpr counters (0..8, sometimes past the register area), overflow area S+0x600, register save area S+0x500 (8 GPR
slots + 8 doubles). Integer slots hold pointers into a scratch string at S+0x800 (so %s / %n are safe; their values are
also printed as numbers, with the top bit set they exercise negative %d) or small numbers in slots %s never reaches."""
import struct

FMTS = [b"%d %i %u %x %X %o", b"%5d|%-5d|%05d|%+d|% d|%.3d", b"%s|%.2s|%10s|%-10s|%.0s", b"%c%c%c", b"%p %#x %#o %#X",
        b"%ld %lu %lx %hd %hu %hx", b"%lld %llu %llx %qd", b"%*d|%-*d|%.*d|%*.*d", b"%f %e %g %E %G", b"%.2f %10.3e %-8.1g %#g",
        b"%#.0f %#.0e %.0f %+f % f", b"plain text only", b"%%|%5%|%n|%hn|%ln|%lln", b"%D %O %U", b"%L %h %q", b"%",
        b"abc%", b"%010.4d|%-+8d|%#08x", b"%.10d %.0d %.0x", b"%s %s %s %s %s %s %s %s %s %s", b"%d%d%d%d%d%d%d%d%d%d%d",
        b"%f %f %f %f %f %f %f %f %f %f", b"%lld %lld %lld %lld %lld", b"%40s|%-40s|%40d", b"%y %k %Z",
        b"%lo %ho %llo %lX %hX %llX", b"%040d|%-040d|%040x|%+040d", b"%.50s|%.3s|%.60s", b"%s %s %s %s %s %s %s %s %s %s"]
NULL_OK = (b"%s %s %s %s %s %s %s %s %s %s", b"%.50s|%.3s|%.60s", b"%s|%.2s|%10s|%-10s|%.0s")


def setup(rng, S):
    p = []

    def put(base, blob):
        blob = bytes(blob) + bytes(-len(blob) % 4)
        p.extend((base + i, int.from_bytes(blob[i:i + 4], "big")) for i in range(0, len(blob), 4))

    mode = rng.choice([0x208, 0x208, 0x208, 0, 8])
    p += [(S + 0x100, S + 0x2000), (S + 0x108, 0x7FFFFFFF),
          (S + 0x10C, (mode << 16) | rng.choice([0, 1, 2]) if mode else 0x02080000)]
    fmt = rng.choice(FMTS)
    put(S + 0x300, fmt + b"\0")
    small = b"*" in fmt                 # '*' widths / precisions come from the integer slots: keep them small
    put(S + 0x800, b"hello, world! the quick brown fox jumps over" + b"\0" * 8)
    g = rng.choice([0, 0, 1, 3, 5, 7, 8, 8, 0xFE, 0xF0])     # negative counters take GCC's "reset to 8" overflow path
    fpr = rng.choice([0, 0, 2, 7, 8])
    p += [(S + 0x400, (g << 24) | (fpr << 16)), (S + 0x404, S + 0x600), (S + 0x408, S + 0x500)]
    nulls = fmt in NULL_OK
    for k in range(8):
        v = rng.randrange(-20, 21) & 0xFFFFFFFF if small else S + 0x800 + rng.randrange(0, 40)
        if nulls and rng.random() < 0.3:
            v = 0                       # NULL %s argument -> "(null)"
        p.append((S + 0x500 + 4 * k, v))
    for k in range(8):
        d = rng.choice([0.0, -0.0, 1.0, -1.5, 3.14159, 1e10, 1e-5, 123456.789, -2.5e-3, 1e30, 0.5, 99.99])
        put(S + 0x520 + 8 * k, struct.pack(">d", d))
    for k in range(48):
        if small:
            p.append((S + 0x600 + 4 * k, rng.randrange(-20, 21) & 0xFFFFFFFF))
        elif k % 2 == 0:
            p.append((S + 0x600 + 4 * k, S + 0x800 + rng.randrange(0, 40)))
        else:
            p.append((S + 0x600 + 4 * k, rng.choice([S + 0x800, S + 0x810, S + 0x820])))
    for o in range(0, 0x100, 4):
        p.append((S + 0x2000 + o, 0xAAAAAAAA))
    return p
