// Dolphin MIX.c: MIXInitChannel (0x800CDC6C, func_800CDC6C). Records the voice's mixer settings in its channel (0x60-byte
// entries at 0x80243580, indexed by the voice index), lets __MIXSetPan (0x800CDAD4) derive the pan / surround attenuations,
// converts the dB sums to linear volumes for the current sound mode (mono, stereo / surround, Dolby Pro Logic II; aux sends
// pre-fader when the mode bit is set) and writes them, with the matching mixer-control bits, into the voice's PB.
#include <stdint.h>
extern "C" {

void func_800CDAD4(uint8_t *chan);    // __MIXSetPan
int func_8008B060(void);              // OSDisableInterrupts
void func_8008B088(int level);        // OSRestoreInterrupts

#define H(p, off) (*(uint16_t *)((uint8_t *)(p) + (off)))
#define W(p, off) (*(uint32_t *)((uint8_t *)(p) + (off)))
#define I(p, off) (*(int32_t *)((uint8_t *)(p) + (off)))
#define SDA(off) (*(int32_t *)(0x802613A0u - (off)))
#define VOLTAB ((const uint16_t *)0x8018EAE0u)  // index = dB * 10, valid -903 .. 59

static inline uint16_t vol(int32_t db) {
    if (db <= -904) return 0;
    if (db >= 60) return 0xFF64;
    return VOLTAB[db];
}

void func_800CDC6C(uint8_t *vpb, uint32_t mode, int32_t input, int32_t auxA, int32_t auxB, int32_t pan, int32_t span, int32_t fader) {
    uint8_t *c = (uint8_t *)0x80243580u + W(vpb, 0x18) * 0x60;
    uint32_t mix = 0;
    int level;

    W(c, 0) = (uint32_t)vpb;
    W(c, 4) = mode & 7;
    I(c, 8) = input;
    I(c, 0xC) = auxA;
    I(c, 0x10) = auxB;
    I(c, 0x14) = pan;
    I(c, 0x18) = span;
    I(c, 0x1C) = fader;
    func_800CDAD4(c);
    H(c, 0x38) = (W(c, 4) & 4) ? 0 : vol(input);

    switch (SDA(0x7500)) {
    case 0:
        H(c, 0x3C) = vol(I(c, 0x1C) + I(c, 0x28));
        H(c, 0x40) = vol(I(c, 0x1C) + I(c, 0x28));
        H(c, 0x44) = vol(I(c, 0x1C) + I(c, 0x2C) - 30);
        if (W(c, 4) & 1) {
            H(c, 0x48) = vol(I(c, 0xC) + I(c, 0x28));
            H(c, 0x4C) = vol(I(c, 0xC) + I(c, 0x28));
            H(c, 0x50) = vol(I(c, 0xC) + I(c, 0x2C) - 30);
        } else {
            H(c, 0x48) = vol(I(c, 0x1C) + I(c, 0xC) + I(c, 0x28));
            H(c, 0x4C) = vol(I(c, 0x1C) + I(c, 0xC) + I(c, 0x28));
            H(c, 0x50) = vol(I(c, 0x1C) + I(c, 0xC) + I(c, 0x2C) - 30);
        }
        if (W(c, 4) & 2) {
            H(c, 0x54) = vol(I(c, 0x10) + I(c, 0x28));
            H(c, 0x58) = vol(I(c, 0x10) + I(c, 0x28));
            H(c, 0x5C) = vol(I(c, 0x10) + I(c, 0x2C) - 30);
        } else {
            H(c, 0x54) = vol(I(c, 0x1C) + I(c, 0x10) + I(c, 0x28));
            H(c, 0x58) = vol(I(c, 0x1C) + I(c, 0x10) + I(c, 0x28));
            H(c, 0x5C) = vol(I(c, 0x1C) + I(c, 0x10) + I(c, 0x2C) - 30);
        }
        break;
    case 1:
    case 2:
        H(c, 0x3C) = vol(I(c, 0x1C) + I(c, 0x20) + I(c, 0x28));
        H(c, 0x40) = vol(I(c, 0x1C) + I(c, 0x24) + I(c, 0x28));
        H(c, 0x44) = vol(I(c, 0x1C) + I(c, 0x2C) - 30);
        if (W(c, 4) & 1) {
            H(c, 0x48) = vol(I(c, 0xC) + I(c, 0x20) + I(c, 0x28));
            H(c, 0x4C) = vol(I(c, 0xC) + I(c, 0x24) + I(c, 0x28));
            H(c, 0x50) = vol(I(c, 0xC) + I(c, 0x2C) - 30);
        } else {
            H(c, 0x48) = vol(I(c, 0x1C) + I(c, 0xC) + I(c, 0x20) + I(c, 0x28));
            H(c, 0x4C) = vol(I(c, 0x1C) + I(c, 0xC) + I(c, 0x24) + I(c, 0x28));
            H(c, 0x50) = vol(I(c, 0x1C) + I(c, 0xC) + I(c, 0x2C) - 30);
        }
        if (W(c, 4) & 2) {
            H(c, 0x54) = vol(I(c, 0x10) + I(c, 0x20) + I(c, 0x28));
            H(c, 0x58) = vol(I(c, 0x10) + I(c, 0x24) + I(c, 0x28));
            H(c, 0x5C) = vol(I(c, 0x10) + I(c, 0x2C) - 30);
        } else {
            H(c, 0x54) = vol(I(c, 0x1C) + I(c, 0x10) + I(c, 0x20) + I(c, 0x28));
            H(c, 0x58) = vol(I(c, 0x1C) + I(c, 0x10) + I(c, 0x24) + I(c, 0x28));
            H(c, 0x5C) = vol(I(c, 0x1C) + I(c, 0x10) + I(c, 0x2C) - 30);
        }
        break;
    case 3:
        H(c, 0x3C) = vol(I(c, 0x1C) + I(c, 0x20) + I(c, 0x28));
        H(c, 0x40) = vol(I(c, 0x1C) + I(c, 0x24) + I(c, 0x28));
        H(c, 0x54) = vol(I(c, 0x1C) + I(c, 0x30) + I(c, 0x2C));
        H(c, 0x58) = vol(I(c, 0x1C) + I(c, 0x34) + I(c, 0x2C));
        if (W(c, 4) & 1) {
            H(c, 0x48) = vol(I(c, 0xC) + I(c, 0x20) + I(c, 0x28));
            H(c, 0x4C) = vol(I(c, 0xC) + I(c, 0x24) + I(c, 0x28));
            H(c, 0x50) = vol(I(c, 0xC) + I(c, 0x30) + I(c, 0x2C));
            H(c, 0x5C) = vol(I(c, 0xC) + I(c, 0x34) + I(c, 0x2C));
        } else {
            H(c, 0x48) = vol(I(c, 0x1C) + I(c, 0xC) + I(c, 0x20) + I(c, 0x28));
            H(c, 0x4C) = vol(I(c, 0x1C) + I(c, 0xC) + I(c, 0x24) + I(c, 0x28));
            H(c, 0x50) = vol(I(c, 0x1C) + I(c, 0xC) + I(c, 0x30) + I(c, 0x2C));
            H(c, 0x5C) = vol(I(c, 0x1C) + I(c, 0xC) + I(c, 0x34) + I(c, 0x2C));
        }
        mix |= 0x4000;
        break;
    }

    level = func_8008B060();
    H(vpb, 0x19C) = H(c, 0x38);
    H(vpb, 0x19E) = 0;
    H(vpb, 0x14A) = H(c, 0x3C);
    if (H(c, 0x3C)) mix |= 1;
    H(vpb, 0x14C) = 0;
    H(vpb, 0x14E) = H(c, 0x40);
    if (H(c, 0x40)) mix |= 2;
    H(vpb, 0x150) = 0;
    H(vpb, 0x152) = H(c, 0x48);
    if (H(c, 0x48)) mix |= 0x10;
    H(vpb, 0x154) = 0;
    H(vpb, 0x156) = H(c, 0x4C);
    if (H(c, 0x4C)) mix |= 0x20;
    H(vpb, 0x158) = 0;
    H(vpb, 0x15A) = H(c, 0x54);
    if (H(c, 0x54)) mix |= 0x200;
    H(vpb, 0x15C) = 0;
    H(vpb, 0x15E) = H(c, 0x58);
    if (H(c, 0x58)) mix |= 0x400;
    H(vpb, 0x160) = 0;
    H(vpb, 0x162) = H(c, 0x5C);
    if (H(c, 0x5C)) mix |= 0x1000;
    H(vpb, 0x164) = 0;
    H(vpb, 0x166) = H(c, 0x44);
    if (H(c, 0x44)) mix |= 4;
    H(vpb, 0x168) = 0;
    H(vpb, 0x16A) = H(c, 0x50);
    if (H(c, 0x50)) mix |= 0x80;
    H(vpb, 0x16C) = 0;
    H(vpb, 0x144) = mix;
    W(vpb, 0x1C) |= 0x212;
    func_8008B088(level);
}
}
