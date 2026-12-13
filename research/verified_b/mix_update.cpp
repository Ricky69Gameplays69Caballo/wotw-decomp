// Dolphin MIX.c: MIXUpdateSettings (0x800CECA8, func_800CECA8), called every audio frame. For each of the 64 channels with a
// voice it applies the pending flags in the channel mode word: 0x20000000 commit the input-volume ramp, 0x10000000 recompute
// the input volume, 0x80000000 commit the mixer ramps, 0x40000000 recompute the mixer targets for the sound mode. Changed
// volumes go to the voice PB as start value + per-sample delta ((target - current) / 160) with the mixer-control bits.
// Finally the aux-return level index (0x80259E98) steps one notch toward its target (0x80259E9C).
#include <stdint.h>
extern "C" {

void func_8009AE2C(uint8_t v);   // set aux A return volume
void func_8009AE58(uint8_t v);   // set aux B return volume

#define H(p, off) (*(uint16_t *)((uint8_t *)(p) + (off)))
#define W(p, off) (*(uint32_t *)((uint8_t *)(p) + (off)))
#define I(p, off) (*(int32_t *)((uint8_t *)(p) + (off)))
#define SDA(off) (*(int32_t *)(0x802613A0u - (off)))
#define VOLTAB ((const uint16_t *)0x8018EAE0u)
#define RETTAB ((const uint8_t *)0x8018EF5Cu)

static inline uint16_t vol(int32_t db) {
    if (db <= -904) return 0;
    if (db >= 60) return 0xFF64;
    return VOLTAB[db];
}

static inline uint32_t targets(uint8_t *c) {
    switch (SDA(0x7500)) {
    case 0:
        H(c, 0x3E) = vol(I(c, 0x1C) + I(c, 0x28));
        H(c, 0x42) = vol(I(c, 0x1C) + I(c, 0x28));
        H(c, 0x46) = vol(I(c, 0x1C) + I(c, 0x2C) - 30);
        if (W(c, 4) & 1) {
            H(c, 0x4A) = vol(I(c, 0xC) + I(c, 0x28));
            H(c, 0x4E) = vol(I(c, 0xC) + I(c, 0x28));
            H(c, 0x52) = vol(I(c, 0xC) + I(c, 0x2C) - 30);
        } else {
            H(c, 0x4A) = vol(I(c, 0x1C) + I(c, 0xC) + I(c, 0x28));
            H(c, 0x4E) = vol(I(c, 0x1C) + I(c, 0xC) + I(c, 0x28));
            H(c, 0x52) = vol(I(c, 0x1C) + I(c, 0xC) + I(c, 0x2C) - 30);
        }
        if (W(c, 4) & 2) {
            H(c, 0x56) = vol(I(c, 0x10) + I(c, 0x28));
            H(c, 0x5A) = vol(I(c, 0x10) + I(c, 0x28));
            H(c, 0x5E) = vol(I(c, 0x10) + I(c, 0x2C) - 30);
        } else {
            H(c, 0x56) = vol(I(c, 0x1C) + I(c, 0x10) + I(c, 0x28));
            H(c, 0x5A) = vol(I(c, 0x1C) + I(c, 0x10) + I(c, 0x28));
            H(c, 0x5E) = vol(I(c, 0x1C) + I(c, 0x10) + I(c, 0x2C) - 30);
        }
        return 0;
    case 1:
    case 2:
        H(c, 0x3E) = vol(I(c, 0x1C) + I(c, 0x20) + I(c, 0x28));
        H(c, 0x42) = vol(I(c, 0x1C) + I(c, 0x24) + I(c, 0x28));
        H(c, 0x46) = vol(I(c, 0x1C) + I(c, 0x2C) - 30);
        if (W(c, 4) & 1) {
            H(c, 0x4A) = vol(I(c, 0xC) + I(c, 0x20) + I(c, 0x28));
            H(c, 0x4E) = vol(I(c, 0xC) + I(c, 0x24) + I(c, 0x28));
            H(c, 0x52) = vol(I(c, 0xC) + I(c, 0x2C) - 30);
        } else {
            H(c, 0x4A) = vol(I(c, 0x1C) + I(c, 0xC) + I(c, 0x20) + I(c, 0x28));
            H(c, 0x4E) = vol(I(c, 0x1C) + I(c, 0xC) + I(c, 0x24) + I(c, 0x28));
            H(c, 0x52) = vol(I(c, 0x1C) + I(c, 0xC) + I(c, 0x2C) - 30);
        }
        if (W(c, 4) & 2) {
            H(c, 0x56) = vol(I(c, 0x10) + I(c, 0x20) + I(c, 0x28));
            H(c, 0x5A) = vol(I(c, 0x10) + I(c, 0x24) + I(c, 0x28));
            H(c, 0x5E) = vol(I(c, 0x10) + I(c, 0x2C) - 30);
        } else {
            H(c, 0x56) = vol(I(c, 0x1C) + I(c, 0x10) + I(c, 0x20) + I(c, 0x28));
            H(c, 0x5A) = vol(I(c, 0x1C) + I(c, 0x10) + I(c, 0x24) + I(c, 0x28));
            H(c, 0x5E) = vol(I(c, 0x1C) + I(c, 0x10) + I(c, 0x2C) - 30);
        }
        return 0;
    case 3:
        H(c, 0x3E) = vol(I(c, 0x1C) + I(c, 0x20) + I(c, 0x28));
        H(c, 0x42) = vol(I(c, 0x1C) + I(c, 0x24) + I(c, 0x28));
        H(c, 0x56) = vol(I(c, 0x1C) + I(c, 0x30) + I(c, 0x2C));
        H(c, 0x5A) = vol(I(c, 0x1C) + I(c, 0x34) + I(c, 0x2C));
        if (W(c, 4) & 1) {
            H(c, 0x4A) = vol(I(c, 0xC) + I(c, 0x20) + I(c, 0x28));
            H(c, 0x4E) = vol(I(c, 0xC) + I(c, 0x24) + I(c, 0x28));
            H(c, 0x52) = vol(I(c, 0xC) + I(c, 0x30) + I(c, 0x2C));
            H(c, 0x5E) = vol(I(c, 0xC) + I(c, 0x34) + I(c, 0x2C));
        } else {
            H(c, 0x4A) = vol(I(c, 0x1C) + I(c, 0xC) + I(c, 0x20) + I(c, 0x28));
            H(c, 0x4E) = vol(I(c, 0x1C) + I(c, 0xC) + I(c, 0x24) + I(c, 0x28));
            H(c, 0x52) = vol(I(c, 0x1C) + I(c, 0xC) + I(c, 0x30) + I(c, 0x2C));
            H(c, 0x5E) = vol(I(c, 0x1C) + I(c, 0xC) + I(c, 0x34) + I(c, 0x2C));
        }
        return 0x4000;
    }
    return 0;
}

// start value at *p, delta at p[1]; sets the volume bit when nonzero and the ramp bit when the delta is nonzero
static inline uint16_t *pair(uint16_t *p, uint8_t *c, uint32_t off, uint32_t vbit, uint32_t rbit, uint32_t *mix) {
    int32_t d;
    p[0] = H(c, off);
    if (H(c, off)) *mix |= vbit;
    d = ((int32_t)H(c, off + 2) - (int32_t)H(c, off)) / 160;
    p[1] = (uint16_t)d;
    if ((uint16_t)d) *mix |= rbit;
    return p + 2;
}

void func_800CECA8(void) {
    uint8_t *c = (uint8_t *)0x80243580u;
    int i;

    for (i = 0; i < 64; i++, c += 0x60) {
        uint8_t *vpb = (uint8_t *)W(c, 0);
        int in = 0, mx = 0;
        uint32_t mix = 0;
        if (!vpb) continue;
        if (W(c, 4) & 0x20000000) {
            in = 1;
            H(c, 0x38) = H(c, 0x3A);
            W(c, 4) &= ~0x20000000u;
        }
        if (W(c, 4) & 0x10000000) {
            H(c, 0x3A) = (W(c, 4) & 4) ? 0 : vol(I(c, 8));
            in = 1;
            W(c, 4) &= ~0x10000000u;
            W(c, 4) |= 0x20000000;
        }
        if (W(c, 4) & 0x80000000) {
            mx = 1;
            H(c, 0x3C) = H(c, 0x3E);
            H(c, 0x40) = H(c, 0x42);
            H(c, 0x44) = H(c, 0x46);
            H(c, 0x48) = H(c, 0x4A);
            H(c, 0x4C) = H(c, 0x4E);
            H(c, 0x50) = H(c, 0x52);
            H(c, 0x54) = H(c, 0x56);
            H(c, 0x58) = H(c, 0x5A);
            H(c, 0x5C) = H(c, 0x5E);
            W(c, 4) &= 0x7FFFFFFF;
        }
        if (W(c, 4) & 0x40000000) {
            mix |= targets(c);
            mx = 1;
            W(c, 4) &= ~0x40000000u;
            W(c, 4) |= 0x80000000;
        }
        if (in) {
            H(vpb, 0x19C) = H(c, 0x38);
            H(vpb, 0x19E) = (uint16_t)(((int32_t)H(c, 0x3A) - (int32_t)H(c, 0x38)) / 160);
            W(vpb, 0x1C) |= 0x200;
        }
        if (mx) {
            uint16_t *p = (uint16_t *)(vpb + 0x14A);
            p = pair(p, c, 0x3C, 1, 8, &mix);
            p = pair(p, c, 0x40, 2, 8, &mix);
            p = pair(p, c, 0x48, 0x10, 0x40, &mix);
            p = pair(p, c, 0x4C, 0x20, 0x40, &mix);
            p = pair(p, c, 0x54, 0x200, 0x800, &mix);
            p = pair(p, c, 0x58, 0x400, 0x800, &mix);
            p = pair(p, c, 0x5C, 0x1000, 0x2000, &mix);
            p = pair(p, c, 0x44, 4, 8, &mix);
            pair(p, c, 0x50, 0x80, 0x100, &mix);
            H(vpb, 0x144) = mix;
            W(vpb, 0x1C) |= 0x12;
        }
    }
    if (SDA(0x7504) > SDA(0x7508)) {
        SDA(0x7508) = SDA(0x7508) + 1;
        func_8009AE2C(RETTAB[SDA(0x7508)]);
        func_8009AE58(RETTAB[SDA(0x7508)]);
    } else if (SDA(0x7504) < SDA(0x7508)) {
        SDA(0x7508) = SDA(0x7508) - 1;
        func_8009AE2C(RETTAB[SDA(0x7508)]);
        func_8009AE58(RETTAB[SDA(0x7508)]);
    }
}
}
