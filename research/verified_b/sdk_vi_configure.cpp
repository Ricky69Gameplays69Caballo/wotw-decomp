// Dolphin SDK vi.c VIConfigure (0x80097F60): applies a render mode {tv mode +0, fb width +4, xfb height +8, origin
// +0xA / +0xC, size +0xE / +0x10, xfb mode +0x14}. Checks the requested TV format against the boot format (prints
// the debug-mode warning once, panics on an incompatible combination), fills the shadow record (display / frame
// buffer / pan geometry, 3D flag), selects the timing record, adjusts the display position by the SRAM offsets,
// then rebuilds the display-control, horizontal-scaling, timing, stride and picture-configuration registers --
// setting the matching bits in the 64-bit changed mask -- and finally the frame-buffer and vertical registers.
#include <stdint.h>

#define SDA(off) (*(volatile uint32_t *)(0x802613A0u - (off)))
#define changedHi SDA(0x77F8)
#define changedLo SDA(0x77F4)
#define SH 0x801EF5D8u
#define TAB 0x80186A70u
#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define H(a) (*(volatile uint16_t *)(uint32_t)(a))
#define SH16(a) (*(volatile int16_t *)(uint32_t)(a))
#define W(a) (*(volatile uint32_t *)(uint32_t)(a))

extern "C" {
int func_8008B060(void);
int func_8008B088(int level);
void func_8008A9B4(uint32_t fmt, ...);                             // OSReport
void func_8008AA34(uint32_t file, int line, uint32_t fmt, ...);    // OSPanic
uint32_t func_80097348(uint32_t mode);                             // getTiming
void func_80097AEC(uint32_t a, uint32_t b, uint32_t c, uint32_t d, uint32_t e);   // setFbbRegs
void func_80097DC0(uint32_t a, uint32_t b, uint32_t c, uint32_t d, uint32_t e, uint32_t f, uint32_t g, uint32_t h,
                   uint32_t black);                                // setVerticalRegs

static inline void hi(uint32_t bits) {
    uint32_t h = changedHi, l = changedLo;
    changedLo = l;
    changedHi = h | bits;
}

static inline void lo(uint32_t bits) {
    uint32_t h = changedHi, l = changedLo;
    changedLo = l | bits;
    changedHi = h;
}

void func_80097F60(uint32_t rm) {   // VIConfigure
    int level = func_8008B060();
    uint32_t nonInter = W(rm) & 3;
    if (W(SH + 0x114) != nonInter) {
        SDA(0x7800) = 1;
        W(SH + 0x114) = nonInter;
    }
    int32_t bootTv = (int32_t)W(0x800000CCu);
    uint32_t newTv = W(rm) >> 2;
    if (newTv == 4 && SDA(0x77CC) == 0) {
        SDA(0x77CC) = 1;
        func_8008A9B4(TAB + 0x260);
        func_8008A9B4(TAB + 0x28C);
        func_8008A9B4(TAB + 0x2B8);
        func_8008A9B4(TAB + 0x2E4);
        func_8008A9B4(TAB + 0x310);
        func_8008A9B4(TAB + 0x33C);
        func_8008A9B4(TAB + 0x260);
    }
    int ok;
    switch (bootTv) {
    case 0:
    case 2:
    case 6:
        ok = newTv == 0 || newTv == 2 || newTv == 6;
        break;
    case 1:
    case 5:
        ok = newTv == 1 || newTv == 5;
        break;
    default:
        ok = 0;
        break;
    }
    if (!ok)
        func_8008AA34(0x802595E4u, 0x774, TAB + 0x368, bootTv, newTv);
    W(SH + 0x118) = (newTv == 0 || newTv == 2) ? (uint32_t)bootTv : newTv;
    H(SH + 0xF0) = H(rm + 0xA);
    H(SH + 0xF2) = W(SH + 0x114) == 1 ? (uint16_t)(H(rm + 0xC) << 1) : H(rm + 0xC);
    H(SH + 0xF4) = H(rm + 0xE);
    H(SH + 0x102) = H(rm + 4);
    H(SH + 0x104) = H(rm + 8);
    W(SH + 0x110) = W(rm + 0x14);
    H(SH + 0x10A) = H(SH + 0x102);
    H(SH + 0x10C) = H(SH + 0x104);
    H(SH + 0x106) = 0;
    H(SH + 0x108) = 0;
    uint32_t ni = W(SH + 0x114);
    uint16_t dsy;
    if (ni == 2 || ni == 3)
        dsy = H(SH + 0x10C);
    else if (W(SH + 0x110) == 0)
        dsy = (uint16_t)(H(SH + 0x10C) << 1);
    else
        dsy = H(SH + 0x10C);
    H(SH + 0xF6) = dsy;
    W(SH + 0x134) = W(SH + 0x114) == 3 ? 1 : 0;
    uint32_t tm = func_80097348(W(SH + 0x118) * 4 + W(SH + 0x114));
    W(SH + 0x144) = tm;
    // AdjustPosition(acv)
    int32_t lim = 0x2D0 - H(SH + 0xF4);
    uint32_t acv = H(tm + 2);
    int32_t dpx = SH16(SH + 0xF0) + SH16(0x802613A0u - 0x7804);
    H(SH + 0xF8) = (uint16_t)(dpx > lim ? lim : (dpx < 0 ? 0 : dpx));
    int32_t field = W(SH + 0x110) == 0 ? 2 : 1;
    uint16_t dpy = H(SH + 0xF2);
    int32_t offV = SH16(0x802613A0u - 0x7802);
    int32_t odd = dpy & 1;
    int32_t ay = (int16_t)dpy + offV;
    H(SH + 0xFA) = (uint16_t)(ay > odd ? ay : odd);
    int32_t lines = (int16_t)acv * 2 - odd;
    uint16_t dsy2 = H(SH + 0xF6);
    int32_t py = SH16(SH + 0xF2);
    int32_t over = (int16_t)dsy2 + offV + py;
    over = over - lines > 0 ? over - lines : 0;
    int32_t under = py + offV;
    under = under - odd < 0 ? under - odd : 0;
    H(SH + 0xFC) = (uint16_t)(dsy2 + under - over);
    py = SH16(SH + 0xF2);
    int32_t under2 = py + offV;
    under2 = under2 - odd < 0 ? under2 - odd : 0;
    H(SH + 0xFE) = (uint16_t)(H(SH + 0x108) - under2 / field);
    int32_t over3 = SH16(SH + 0xF6) + offV + SH16(SH + 0xF2);
    over3 = over3 - lines > 0 ? over3 - lines : 0;
    int32_t under3 = SH16(SH + 0xF2) + offV;
    under3 = under3 - odd < 0 ? under3 - odd : 0;
    H(SH + 0x100) = (uint16_t)(H(SH + 0x10C) + under3 / field - over3 / field);
    if (SDA(0x7808) == 0)
        W(SH + 0x118) = 3;
    uint32_t hlw = H(tm + 0x18);
    uint32_t extra = ((int32_t)hlw % 2 & 0xFFFF) ? H(tm + 0x1A) : 0;
    H(SH + 0x32) = (uint16_t)(extra + 1);
    hi(0x40);
    H(SH + 0x30) = (uint16_t)((((int32_t)hlw / 2) & 0xFFFF) + 1 | 0x1000);
    hi(0x80);
    uint32_t dcr = H(SH + 2);
    ni = W(SH + 0x114);
    if (ni == 2 || ni == 3)
        dcr = (dcr & ~4u) | 4;
    else
        dcr = (dcr & ~4u) | ((ni << 2) & 4);
    uint32_t tv = W(SH + 0x118);
    uint32_t is3D = W(SH + 0x134);
    dcr = (dcr & ~8u) | (is3D << 3);
    if (tv == 4 || tv - 5 <= 1)
        dcr = dcr & ~0x300u;
    else
        dcr = (dcr & ~0x300u) | (tv << 8);
    H(SH + 2) = (uint16_t)dcr;
    hi(0x40000000u);
    uint32_t mode = W(rm);
    uint16_t v6c = H(SH + 0x6C);
    H(SH + 0x6C) = (mode == 2 || mode == 3 || mode == 0x1A) ? (uint16_t)((v6c & ~1) | 1) : (uint16_t)(v6c & ~1);
    lo(0x200);
    uint32_t dispW = H(SH + 0xF4);
    uint32_t panW = H(SH + 0x10A);
    uint32_t src = (is3D ? panW * 2 : panW) & 0xFFFF;
    if (src < dispW) {
        H(SH + 0x4A) = (uint16_t)(((src * 256 - 1 + dispW) / dispW) | 0x1000);
        lo(0x04000000u);
        H(SH + 0x70) = (uint16_t)src;
        lo(0x80);
    } else {
        H(SH + 0x4A) = 0x100;
        lo(0x04000000u);
    }
    uint32_t adjX = H(SH + 0xF8);
    uint32_t right = 0x2D0 - dispW;
    H(SH + 6) = H(tm + 0x1A);
    hi(0x10000000u);
    H(SH + 4) = (uint16_t)(B(tm + 0x1E) | (B(tm + 0x1D) << 8));
    hi(0x20000000u);
    uint32_t hbe = B(tm + 0x1F) + adjX - 0x28;
    H(SH + 0xA) = (uint16_t)(B(tm + 0x1C) | ((hbe << 7) & 0xFF80));
    hi(0x04000000u);
    H(SH + 8) = (uint16_t)((hbe >> 9) | ((H(tm + 0x20) + adjX + 0x28 - right) << 1));
    hi(0x08000000u);
    H(SH + 0x16) = (uint16_t)(B(tm + 0xC) | (H(tm + 0x10) << 5));
    hi(0x100000);
    H(SH + 0x14) = (uint16_t)(B(tm + 0xE) | (H(tm + 0x14) << 5));
    hi(0x200000);
    H(SH + 0x1A) = (uint16_t)(B(tm + 0xD) | (H(tm + 0x12) << 5));
    hi(0x40000);
    H(SH + 0x18) = (uint16_t)(B(tm + 0xF) | (H(tm + 0x16) << 5));
    hi(0x80000);
    int32_t fbw = H(SH + 0x102);
    uint32_t fbmode = W(SH + 0x110);
    int32_t panX = H(SH + 0x106);
    B(SH + 0x11C) = (uint8_t)((fbw + 15) / 16);
    B(SH + 0x11D) = fbmode == 0 ? B(SH + 0x11C) : (uint8_t)(B(SH + 0x11C) << 1);
    B(SH + 0x12C) = (uint8_t)(panX - panX / 16 * 16);
    B(SH + 0x11E) = (uint8_t)((int32_t)(B(SH + 0x12C) + panW + 15) / 16);
    H(SH + 0x48) = (uint16_t)(B(SH + 0x11D) | (B(SH + 0x11E) << 8));
    lo(0x08000000u);
    if (SDA(0x77D0) != 0)
        func_80097AEC(SH + 0xF0, SH + 0x124, SH + 0x128, SH + 0x13C, SH + 0x140);
    func_80097DC0(H(SH + 0xFA), H(SH + 0xFC), B(tm), H(tm + 2), H(tm + 4), H(tm + 6), H(tm + 8), H(tm + 0xA),
                  W(SH + 0x130));
    func_8008B088(level);
}
}
