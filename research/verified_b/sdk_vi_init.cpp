// Dolphin SDK vi.c VIInit (0x800975E8): initialises the VI once -- re-runs __VIInit when the display is off, clears
// the change masks, programs the anti-aliasing filter taps from the table at 0x80186A70 + 0x1C0, reads the display
// offset from SRAM, derives the TV mode from the display control register (EURGB60 when the boot info asks for it),
// selects the timing record, fills the horizontal/vertical shadow record with the default 640-wide display and the
// SRAM-adjusted position / size (AdjustPosition, inlined -- note it reads the previous pan values before they are
// reset), and installs the retrace interrupt handler.
#include <stdint.h>

#define VIH(off) (*(volatile uint16_t *)(0xCC002000u + (off)))
#define SDA(off) (*(volatile uint32_t *)(0x802613A0u - (off)))
#define SDAH(off) (*(volatile uint16_t *)(0x802613A0u - (off)))
#define SH 0x801EF5D8u
#define T (0x80186A70u + 0x1C0)
#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define H(a) (*(volatile uint16_t *)(uint32_t)(a))
#define SH16(a) (*(volatile int16_t *)(uint32_t)(a))
#define W(a) (*(volatile uint32_t *)(uint32_t)(a))

extern "C" {
void func_80088F94(uint32_t version);           // OSRegisterVersion
void func_800973E8(uint32_t mode);              // __VIInit
uint8_t *func_8008C640(void);                   // __OSLockSram
int func_8008CA34(int commit);                  // __OSUnlockSram
uint32_t func_80097348(uint32_t mode);          // getTiming
void func_8008CFE8(uint32_t queue);             // OSInitThreadQueue
void func_8008B0AC(int intr, uint32_t handler); // __OSSetInterruptHandler
void func_8008B4B0(uint32_t mask);              // __OSUnmaskInterrupts

void func_800975E8(void) {   // VIInit
    if (SDA(0x7828) != 0)
        return;
    func_80088F94(SDA(0x7DC0));
    SDA(0x7828) = 1;
    SDA(0x7808) = 1;
    if (!(VIH(2) & 1))
        func_800973E8(0);
    SDA(0x7824) = 0;
    SDA(0x77F4) = 0;
    SDA(0x77F8) = 0;
    SDA(0x77E4) = 0;
    SDA(0x77E8) = 0;
    SDA(0x7800) = 0;
    SDA(0x77F0) = 0;
    SDA(0x7820) = 0;
    VIH(0x4E) = (uint16_t)(H(T + 0) | ((H(T + 2) << 10) & 0xFC00));
    VIH(0x4C) = (uint16_t)((H(T + 2) >> 6) | (H(T + 4) << 4));
    VIH(0x52) = (uint16_t)(H(T + 6) | ((H(T + 8) << 10) & 0xFC00));
    VIH(0x50) = (uint16_t)((H(T + 8) >> 6) | (H(T + 0xA) << 4));
    VIH(0x56) = (uint16_t)(H(T + 0xC) | ((H(T + 0xE) << 10) & 0xFC00));
    VIH(0x54) = (uint16_t)((H(T + 0xE) >> 6) | (H(T + 0x10) << 4));
    VIH(0x5A) = (uint16_t)(H(T + 0x12) | (H(T + 0x14) << 8));
    VIH(0x58) = (uint16_t)(H(T + 0x16) | (H(T + 0x18) << 8));
    VIH(0x5E) = (uint16_t)(H(T + 0x1A) | (H(T + 0x1C) << 8));
    VIH(0x5C) = (uint16_t)(H(T + 0x1E) | (H(T + 0x20) << 8));
    VIH(0x62) = (uint16_t)(H(T + 0x22) | (H(T + 0x24) << 8));
    VIH(0x60) = (uint16_t)(H(T + 0x26) | (H(T + 0x28) << 8));
    VIH(0x66) = (uint16_t)(H(T + 0x2A) | (H(T + 0x2C) << 8));
    VIH(0x64) = (uint16_t)(H(T + 0x2E) | (H(T + 0x30) << 8));
    VIH(0x70) = 0x280;
    uint8_t *sram = func_8008C640();
    SDAH(0x7802) = 0;
    SDAH(0x7804) = (uint16_t)(int8_t)sram[0x10];
    func_8008CA34(0);
    uint16_t dcr = VIH(2);
    W(SH + 0x114) = (dcr >> 2) & 1;
    W(SH + 0x118) = (dcr >> 8) & 3;
    if (W(0x800000CCu) == 1 && W(SH + 0x118) == 0)
        W(SH + 0x118) = 5;
    uint32_t tv = W(SH + 0x118);
    if (tv == 3)
        tv = 0;
    W(SH + 0x144) = func_80097348(tv * 4 + W(SH + 0x114));
    H(SH + 2) = dcr;
    SDA(0x77E0) = W(SH + 0x144);
    SDA(0x77DC) = W(SH + 0x118);
    H(SH + 0xF4) = 0x280;
    uint32_t tm = SDA(0x77E0);
    H(SH + 0xF6) = (uint16_t)(H(tm + 2) << 1);
    H(SH + 0xF0) = (uint16_t)((int32_t)(0x2D0 - H(SH + 0xF4)) / 2);
    H(SH + 0xF2) = 0;
    // AdjustPosition(acv)
    int32_t lim = 0x2D0 - H(SH + 0xF4);
    int32_t offH = SH16(0x802613A0u - 0x7804);
    int32_t dpx = SH16(SH + 0xF0) + offH;
    uint32_t acv = H(tm + 2);
    H(SH + 0xF8) = (uint16_t)(dpx > lim ? lim : (dpx < 0 ? 0 : dpx));
    int32_t field = W(SH + 0x110) == 0 ? 2 : 1;
    uint16_t dpy = H(SH + 0xF2);
    int32_t odd = dpy & 1;
    int32_t offV = SH16(0x802613A0u - 0x7802);
    int32_t ay = (int16_t)dpy + offV;
    H(SH + 0xFA) = (uint16_t)(ay > odd ? ay : odd);
    int32_t lines = (int16_t)acv * 2 - odd;
    uint16_t dsy = H(SH + 0xF6);
    int32_t py = SH16(SH + 0xF2);
    int32_t over = (int16_t)dsy + offV + py;
    over = over - lines > 0 ? over - lines : 0;
    int32_t under = py + offV;
    under = under - odd < 0 ? under - odd : 0;
    H(SH + 0xFC) = (uint16_t)(dsy + under - over);
    py = SH16(SH + 0xF2);
    int32_t under2 = py + offV;
    under2 = under2 - odd < 0 ? under2 - odd : 0;
    H(SH + 0xFE) = (uint16_t)(H(SH + 0x108) - under2 / field);
    int32_t over3 = SH16(SH + 0xF6) + offV + SH16(SH + 0xF2);
    over3 = over3 - lines > 0 ? over3 - lines : 0;
    int32_t under3 = SH16(SH + 0xF2) + offV;
    under3 = under3 - odd < 0 ? under3 - odd : 0;
    H(SH + 0x100) = (uint16_t)(H(SH + 0x10C) + under3 / field - over3 / field);
    H(SH + 0x102) = 0x280;
    H(SH + 0x104) = (uint16_t)(H(tm + 2) << 1);
    H(SH + 0x106) = 0;
    H(SH + 0x108) = 0;
    H(SH + 0x10A) = 0x280;
    H(SH + 0x10C) = (uint16_t)(H(tm + 2) << 1);
    W(SH + 0x110) = 0;
    B(SH + 0x11C) = 0x28;
    B(SH + 0x11D) = 0x28;
    B(SH + 0x11E) = 0x28;
    B(SH + 0x12C) = 0;
    W(SH + 0x130) = 1;
    W(SH + 0x134) = 0;
    func_8008CFE8(0x80259B84u);
    VIH(0x30) = VIH(0x30) & 0x7FFF;
    VIH(0x34) = VIH(0x34) & 0x7FFF;
    SDA(0x7814) = 0;
    SDA(0x7810) = 0;
    func_8008B0AC(0x18, 0x800970D4u);
    func_8008B4B0(0x80);
}
}
