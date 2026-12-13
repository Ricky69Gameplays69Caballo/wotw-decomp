"""__kernel_rem_pio2f tests: x = S+0x100 holds 1..3 integral 8-bit chunks (as floats, sometimes 0 to force the zero / re-
computation paths), y = S+0x200 (output), ipio2 = S+0x400 a 200-entry table of 8-bit chunks (sometimes runs of zeros)."""
import struct


def setup(rng, S):
    f = lambda v: struct.unpack(">I", struct.pack(">f", v))[0]
    p = []
    p.append((S + 0x100, f(float(rng.choice([rng.randrange(1, 256), 255, 128, 1])))))     # leading chunk is never zero
    for k in range(1, 3):
        p.append((S + 0x100 + 4 * k, f(float(rng.choice([0, rng.randrange(256), rng.randrange(256), 255, 128])))))
    zero_run = rng.random() < 0.3
    start = rng.randrange(0, 40)
    run = rng.randrange(1, 4)           # short runs only: long ones overrun the 20-entry arrays (undefined behaviour)
    for k in range(200):
        v = rng.randrange(256)
        if zero_run and start <= k < start + run:
            v = 0
        p.append((S + 0x400 + 4 * k, v))
    for k in range(4):
        p.append((S + 0x200 + 4 * k, 0x7FC00000))
    return p
