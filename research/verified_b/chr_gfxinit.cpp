// Renderer initialisation (0x800B65F8, func_800B65F8): sets the paired-single dequantisation registers GQR2..GQR5, picks the
// video mode, allocates and initialises the GX FIFO, sets the clear colour, presents the first frame buffer, then (on first
// call only) configures the vertex formats used by the character/sprite code and the default render state.
#include <stdint.h>
extern "C" {

void func_800B61F0(int interlaced);                 // video mode select
void *func_800B61C4(uint32_t size);                 // aligned allocation
void *func_80082874(void *dst, int c, uint32_t n);  // memset
void func_80089CF4(void *addr, uint32_t len);       // DCInvalidateRange
void *func_800A9214(void *base, uint32_t size);     // GXInit
void func_800A688C(uint32_t enable);                // GXSetDispCopyGamma / copy setup
void func_800A55C8(uint32_t a, uint32_t b);         // GXSetDrawSync-like
void func_800B635C(void *rmode);                    // render-mode setup
void func_800A660C(void *color, uint32_t z);        // GXSetCopyClear
void func_800A68A0(void *xfb, uint32_t clear);      // GXCopyDisp
void func_800988B8(void *xfb);                      // VISetNextFrameBuffer
void func_80098924(uint32_t black);                 // VISetBlack
void func_80098788(void);                           // VIFlush
void func_800B6178(const char *fmt, ...);           // fatal report
void func_800A4A78(uint32_t fmt, uint32_t attr, uint32_t cnt, uint32_t type, uint32_t frac);   // GXSetVtxAttrFmt
void func_800A6FD4(uint32_t n);                     // GXSetNumTexGens-like
void func_800A7010(uint32_t a, uint32_t b, uint32_t c, uint32_t d, uint32_t e, uint32_t f, uint32_t g);   // GXSetChanCtrl
void func_800A558C(uint32_t n);                     // GXSetNumChans
void func_800A86B8(uint32_t a, uint32_t b);         // GXSetTevOp-like
void func_800AA62C(uint32_t a, uint32_t b, uint32_t c, uint32_t d);   // GXSetBlendMode
void func_800B83E8(void);
void func_800BBCCC(void);
void func_800AECAC(void);
void func_800B879C(uint32_t a, uint32_t b, float x, float y, float z);

#define gFifoSize (*(uint32_t *)0x801887C0u)
#define gRenderMode (*(void **)0x80188760u)
#define gClearColor ((uint8_t *)0x8018875Cu)
#define gFrameBuf (*(void **)0x8018876Cu)
#define gNextFrameBuf (*(void **)0x80188770u)
#define gVideoOn (*(uint32_t *)0x801887B4u)
#define gInitDone (*(uint32_t *)0x80188758u)

void func_800B65F8(int mode, uint32_t r, uint32_t g, uint32_t b) {
    uint32_t color;
    int interlaced;
    void *fifo;

    __asm__ volatile("mtspr 914, %0" : : "r"(0x00040004));   // GQR2: u8 load/store scale
    __asm__ volatile("mtspr 915, %0" : : "r"(0x00050005));   // GQR3: u16
    __asm__ volatile("mtspr 916, %0" : : "r"(0x00060006));   // GQR4: s8
    __asm__ volatile("mtspr 917, %0" : : "r"(0x00070007));   // GQR5: s16

    switch (mode) {
    case 0:
    case 2:
    case 4:
        interlaced = 1;
        break;
    case 1:
    case 3:
    case 5:
        interlaced = 0;
        break;
    }
    func_800B61F0(interlaced);

    fifo = func_800B61C4(gFifoSize + 0x80);
    func_80082874(fifo, 0, gFifoSize);
    func_80089CF4(fifo, gFifoSize);
    func_800A9214(fifo, gFifoSize);
    func_800A688C(0);
    func_800A55C8(1, 8);
    func_800B635C(gRenderMode);
    gClearColor[0] = (uint8_t)r;
    gClearColor[2] = (uint8_t)b;
    gClearColor[1] = (uint8_t)g;
    color = *(uint32_t *)gClearColor;
    func_800A660C(&color, 0x00FFFFFF);
    func_800A68A0(gFrameBuf, 1);
    func_800988B8(gNextFrameBuf);
    func_80098924(1);
    gVideoOn = 1;
    func_80098788();
    if (gInitDone) {
        func_800B6178((const char *)0x800F7EF0u);
        return;
    }

    func_800A4A78(0, 9, 1, 3, 0);
    func_800A4A78(0, 0xA, 0, 1, 0);
    func_800A4A78(0, 0xB, 0, 1, 0);
    func_800A4A78(0, 0xD, 1, 3, 0xB);
    func_800A4A78(1, 9, 1, 3, 0);
    func_800A4A78(1, 0xA, 0, 1, 0);
    func_800A4A78(1, 0xB, 0, 1, 0);
    func_800A4A78(1, 0xD, 1, 0, 8);
    func_800A4A78(2, 9, 1, 3, 0);
    func_800A4A78(2, 0xA, 0, 1, 0);
    func_800A4A78(2, 0xB, 0, 0, 0);
    func_800A4A78(2, 0xD, 1, 3, 0xB);
    func_800A4A78(3, 9, 1, 3, 0);
    func_800A4A78(3, 0xA, 0, 1, 0);
    func_800A4A78(3, 0xB, 0, 0, 0);
    func_800A4A78(3, 0xD, 1, 0, 8);
    func_800A4A78(4, 9, 1, 3, 0);
    func_800A4A78(4, 0xA, 0, 1, 0);
    func_800A4A78(4, 0xB, 1, 5, 0);
    func_800A4A78(4, 0xD, 1, 3, 0xB);
    func_800A4A78(5, 9, 1, 3, 0);
    func_800A4A78(5, 0xA, 0, 1, 0);
    func_800A4A78(5, 0xB, 1, 5, 0);
    func_800A4A78(5, 0xD, 1, 0, 8);
    func_800A4A78(7, 9, 1, 4, 0);
    func_800A4A78(7, 0xB, 1, 5, 0);
    func_800A4A78(7, 0xD, 1, 4, 0);
    func_800A6FD4(1);
    func_800A7010(4, 0, 1, 1, 0, 0, 2);
    func_800A558C(1);
    func_800A86B8(0, 0x1C);
    func_800AA62C(1, 4, 5, 0);
    func_800B83E8();
    func_800BBCCC();
    func_800AECAC();
    func_800B879C(0, 0, *(float *)0x800F7F24u, *(float *)0x800F7F28u, *(float *)0x800F7F2Cu);
    gInitDone = 1;
}
}
