// Dolphin SDK ar.c __ARChecksize (0x8009B960): probes how much ARAM is fitted. Waits for the ARAM to come up, assumes
// the 16 MB internal part (__AR_InternalSize -0x7710), sets AR_SIZE mode 0x23, then -- with inlined __ARReadDMA /
// __ARWriteDMA on the AR DMA registers 0xCC005020..2A -- checks that an expansion answers at 0x1000000, saves the ARAM
// words it is about to clobber, and finds the expansion size from which probe address aliases the base (2 / 4 / 8 /
// 16 / 32 MB, mode bits 0 / 8 / 0x10 / 0x18 / 0x20). The saved words are written back, AR_SIZE gets the mode, and the
// total size goes to __AR_Size (-0x7714) and the OS global 0xD0 (written uncached). __AR_ExpansionSize is SDA -0x770C.
#include <stdint.h>

#define SDA(off) (*(volatile uint32_t *)(0x802613A0u - (off)))
#define DSP(off) (*(volatile uint16_t *)(0xCC005000u + (off)))
#define W(a) (*(volatile uint32_t *)(uint32_t)(a))

extern "C" {
void func_80089D20(void *p, uint32_t n);         // DCFlushRange
void func_80089CF4(void *p, uint32_t n);         // DCInvalidateRange
void *func_80082874(void *p, int c, uint32_t n); // memset
void func_800883F8(void);                        // PPCSync

static inline void dma(int read, uint32_t mm, uint32_t ar) {
    DSP(0x20) = (uint16_t)((DSP(0x20) & 0xFC00) | (mm >> 16));
    DSP(0x22) = (uint16_t)((DSP(0x22) & 0x001F) | (mm & 0xFFFF));
    DSP(0x24) = (uint16_t)((DSP(0x24) & 0xFC00) | (ar >> 16));
    DSP(0x26) = (uint16_t)((DSP(0x26) & 0x001F) | (ar & 0xFFFF));
    if (read)
        DSP(0x28) = (uint16_t)(DSP(0x28) | 0x8000);
    else
        DSP(0x28) = (uint16_t)(DSP(0x28) & ~0x8000);
    DSP(0x28) = (uint16_t)(DSP(0x28) & 0xFC00);
    DSP(0x2A) = (uint16_t)((DSP(0x2A) & 0x001F) | 0x20);
    while (DSP(0x0A) & 0x200) {
    }
    DSP(0x0A) = (uint16_t)((DSP(0x0A) & ~0x88) | 0x20);
}

#define RD(buf, a) dma(1, (uint32_t)(buf), (a))
#define WR(buf, a) dma(0, (uint32_t)(buf), (a))
#define ALIGN(p) ((uint32_t *)(((uint32_t)(p)) & ~31u))

void func_8009B960(void) {   // __ARChecksize
    uint8_t pad_save5[0x40], pad_save4[0x40], pad_save3[0x40], pad_save2[0x40], pad_save1[0x40], pad_buf[0x40],
        pad_dummy[0x40], pad_test[0x40];
    while (!(DSP(0x16) & 1)) {
    }
    uint32_t mode = 3;
    uint32_t size = 0x1000000;
    SDA(0x7710) = 0x1000000;
    DSP(0x12) = (uint16_t)((DSP(0x12) & ~0x3F) | 0x23);
    uint32_t *test = ALIGN(pad_test + 31), *dummy = ALIGN(pad_dummy + 31), *buf = ALIGN(pad_buf + 31);
    uint32_t *save1 = ALIGN(pad_save1 + 31), *save2 = ALIGN(pad_save2 + 31), *save3 = ALIGN(pad_save3 + 31);
    uint32_t *save4 = ALIGN(pad_save4 + 31), *save5 = ALIGN(pad_save5 + 31);
    for (int i = 0; i < 8; i++) {
        ((volatile uint32_t *)test)[i] = 0xDEADBEEFu;
        ((volatile uint32_t *)dummy)[i] = 0xBAD0BAD0u;
    }
    func_80089D20(test, 0x20);
    func_80089D20(dummy, 0x20);
    SDA(0x770C) = 0;
    func_80089CF4(save1, 0x20);
    RD(save1, size);
    func_800883F8();
    WR(test, size);
    func_80082874(buf, 0, 0x20);
    func_80089D20(buf, 0x20);
    RD(buf, size);
    func_800883F8();
    if (*(volatile uint32_t *)buf == *(volatile uint32_t *)test) {
        func_80089CF4(save2, 0x20);
        RD(save2, size + 0x200000);
        func_800883F8();
        func_80089CF4(save3, 0x20);
        RD(save3, size + 0x1000000);
        func_800883F8();
        func_80089CF4(save4, 0x20);
        RD(save4, size + 0x200);
        func_800883F8();
        func_80089CF4(save5, 0x20);
        RD(save5, size + 0x400000);
        func_800883F8();
        WR(dummy, size + 0x200000);
        WR(test, size);
        func_80082874(buf, 0, 0x20);
        func_80089D20(buf, 0x20);
        RD(buf, size + 0x200000);
        func_800883F8();
        if (*(volatile uint32_t *)buf == *(volatile uint32_t *)test) {
            WR(save1, size);
            size += 0x200000;
            SDA(0x770C) = 0x200000;
        } else {
            WR(dummy, size + 0x1000000);
            WR(test, size);
            func_80082874(buf, 0, 0x20);
            func_80089D20(buf, 0x20);
            RD(buf, size + 0x1000000);
            func_800883F8();
            if (*(volatile uint32_t *)buf == *(volatile uint32_t *)test) {
                WR(save1, size);
                WR(save2, size + 0x200000);
                size += 0x400000;
                SDA(0x770C) = 0x400000;
                mode |= 8;
            } else {
                WR(dummy, size + 0x200);
                WR(test, size);
                func_80082874(buf, 0, 0x20);
                func_80089D20(buf, 0x20);
                RD(buf, size + 0x200);
                func_800883F8();
                if (*(volatile uint32_t *)buf == *(volatile uint32_t *)test) {
                    WR(save1, size);
                    WR(save2, size + 0x200000);
                    WR(save3, size + 0x1000000);
                    size += 0x800000;
                    SDA(0x770C) = 0x800000;
                    mode |= 0x10;
                } else {
                    WR(dummy, size + 0x400000);
                    WR(test, size);
                    func_80082874(buf, 0, 0x20);
                    func_80089D20(buf, 0x20);
                    RD(buf, size + 0x400000);
                    func_800883F8();
                    if (*(volatile uint32_t *)buf == *(volatile uint32_t *)test) {
                        WR(save1, size);
                        WR(save2, size + 0x200000);
                        WR(save3, size + 0x1000000);
                        WR(save4, size + 0x200);
                        size += 0x1000000;
                        SDA(0x770C) = 0x1000000;
                        mode |= 0x18;
                    } else {
                        WR(save1, size);
                        WR(save2, size + 0x200000);
                        WR(save3, size + 0x1000000);
                        WR(save4, size + 0x200);
                        WR(save5, size + 0x400000);
                        size += 0x2000000;
                        SDA(0x770C) = 0x2000000;
                        mode |= 0x20;
                    }
                }
            }
        }
        DSP(0x12) = (uint16_t)((DSP(0x12) & ~0x3F) | mode);
    }
    W(0xC00000D0u) = size;   // OSPhysicalToUncached(0xD0)
    SDA(0x7714) = size;
}
}
