// Dolphin SDK GXInit.c GXInit (0x800A9214): resets the __GXData flags, points the register bases at the hardware,
// creates the main FIFO (0x801EFB90) over the caller's buffer, registers the reset function once, enables write
// gathering, seeds the shadow BP / XF registers (TEV colour / alpha stages, indirect, SU scissor, texture-coordinate
// scale, TEV KSEL, matrix indices), programs the token / EFB copy clocks from the bus clock, the texture-cache and
// TLUT regions, clears the perf counters and finally runs __GXInitGX. Returns the FIFO object.
#include <stdint.h>

#define SDA(off) (*(volatile uint32_t *)(0x802613A0u - (off)))
#define SDAF(off) (*(volatile float *)(0x802613A0u - (off)))
#define GX SDA(0x68F8)
#define FIFO 0x801EFB90u
#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define H(a) (*(volatile uint16_t *)(uint32_t)(a))
#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define F(a) (*(volatile float *)(uint32_t)(a))
#define WGPIPE_B (*(volatile uint8_t *)0xCC008000u)
#define WGPIPE_W (*(volatile uint32_t *)0xCC008000u)

extern "C" {
void func_80088F94(uint32_t version);            // OSRegisterVersion
void func_8008BBBC(uint32_t info);               // OSRegisterResetFunction
uint32_t func_8008848C(void);                    // PPCMfhid2
void func_8008849C(uint32_t wpar);               // PPCMtwpar
void func_80088494(uint32_t hid2);               // PPCMthid2
void func_800A55C8(uint32_t op, uint32_t val);   // GXSetMisc
void func_800A403C(void);                        // __GXFifoInit
void func_800A3C70(uint32_t fifo, uint32_t base, uint32_t size);   // GXInitFifoBase
void func_800A3D58(uint32_t fifo);               // GXSetCPUFifo
void func_800A3E80(uint32_t fifo);               // GXSetGPFifo
void func_800A5C80(void);                        // __GXPEInit
void func_800A8364(void);                        // __GXFlushTextureState
void func_800A7A08(uint32_t region, int is32b, uint32_t tmemEven, int sizeEven, uint32_t tmemOdd, int sizeOdd);
void func_800A7AFC(uint32_t region, uint32_t tmem, uint32_t size);   // GXInitTlutRegion
void func_800A8334(uint32_t mask);               // __GXSetIndirectMask
void func_800A7DC0(uint32_t config);             // GXSetTexCacheConfig / tmem config
void func_800A99AC(void);                        // __GXInitGX

static inline void top(uint32_t a, uint32_t id) {
    W(a) = (W(a) & 0x00FFFFFF) | (id << 24);
}

uint32_t func_800A9214(uint32_t base, uint32_t size) {   // GXInit
    func_80088F94(SDA(0x7D08));
    uint32_t gx = GX;
    B(gx + 0x5A8) = 0;
    B(gx + 0x5A9) = 1;
    B(gx + 0x5AA) = 1;
    W(gx + 0x594) = 0;
    W(gx + 0x598) = 0;
    func_800A55C8(1, 0);
    SDA(0x7684) = 0xCC000000u;
    SDA(0x7688) = 0xCC003000u;
    SDA(0x7680) = 0xCC001000u;
    SDA(0x767C) = 0xCC004000u;
    func_800A403C();
    func_800A3C70(FIFO, base, size);
    func_800A3D58(FIFO);
    func_800A3E80(FIFO);
    if (!SDA(0x7664)) {
        func_8008BBBC(0x801881ACu);
        SDA(0x7664) = 1;
    }
    func_800A5C80();
    uint32_t hid2 = func_8008848C();
    func_8008849C(0x0C008000u);
    func_80088494(hid2 | 0x40000000u);
    gx = GX;
    W(gx + 0x204) = 0;
    W(gx + 0x124) = 0x0F0000FFu;
    W(gx + 0x7C) = 0x22000000u;
    for (uint32_t i = 0; i < 16; i++) {
        uint32_t h = i >> 1;
        W(gx + 0x130 + i * 4) = (0xC0 + 2 * i) << 24;
        W(gx + 0x170 + i * 4) = (0xC1 + 2 * i) << 24;
        W(gx + 0x100 + h * 4) = (0x28 + h) << 24;
        W(gx + 0x554 + i * 4) = 0xFF;
        top(gx + 0x1B0 + h * 4, (0xF6 + h) & 0xFF);
    }
    W(gx + 0x120) = 0x27000000u;
    for (uint32_t j = 0; j < 8; j++) {
        W(gx + 0xB8 + j * 4) = (0x30 + 2 * j) << 24;
        W(gx + 0xD8 + j * 4) = (0x31 + 2 * j) << 24;
    }
    top(gx + 0xF8, 0x20);
    top(gx + 0xFC, 0x21);
    top(gx + 0x1D0, 0x41);
    top(gx + 0x1D4, 0x42);
    top(gx + 0x1D8, 0x40);
    top(gx + 0x1DC, 0x43);
    W(gx + 0x1FC) &= ~0x180u;
    F(gx + 0x510) = SDAF(0x68F4);
    F(gx + 0x50C) = SDAF(0x68F0);
    W(gx + 0x5AC) = 0;
    B(gx + 0x5AB) = 0;
    uint32_t clk = (uint32_t)(((uint64_t)W(0x800000F8u) * 0x10624DD3u) >> 32) >> 5;
    func_800A8364();
    WGPIPE_B = 0x61;
    WGPIPE_W = 0x69000400u | (clk >> 11);
    func_800A8364();
    WGPIPE_B = 0x61;
    WGPIPE_W = 0x46000200u | ((uint32_t)(((uint64_t)clk * 0x3E0F83E1u) >> 32) >> 10);
    for (uint32_t k = 0; k < 8; k++) {
        W(gx + 0x1C + k * 4) |= 0x40000000u;
        W(gx + 0x3C + k * 4) |= 0x80000000u;
        WGPIPE_B = 8;
        WGPIPE_B = (uint8_t)(0x80 | k);
        WGPIPE_W = W(gx + 0x3C + k * 4);
    }
    WGPIPE_B = 0x10;
    WGPIPE_W = 0x1000;
    WGPIPE_W = 0x3F;
    WGPIPE_B = 0x10;
    WGPIPE_W = 0x1012;
    WGPIPE_W = 1;
    WGPIPE_B = 0x61;
    WGPIPE_W = 0x5800000Fu;
    for (uint32_t i = 0; i < 8; i++) {
        uint32_t t = 0x801880ECu + i * 4;
        func_800A7A08(GX + 0x208 + i * 16, 0, W(t), 0, W(t + 0x20), 0);
        func_800A7A08(GX + 0x288 + i * 16, 0, W(t + 0x40), 0, W(t + 0x60), 0);
        func_800A7A08(GX + 0x308 + i * 16, 1, W(t + 0x80), 0, W(t + 0xA0), 0);
    }
    for (uint32_t i = 0; i < 16; i++)
        func_800A7AFC(GX + 0x388 + i * 16, 0xC0000 + i * 0x2000, 0x10);
    for (uint32_t i = 0; i < 4; i++)
        func_800A7AFC(GX + 0x388 + (i + 16) * 16, 0xE0000 + i * 0x8000, 0x40);
    H(SDA(0x7684) + 6) = 0;
    gx = GX;
    W(gx + 0x5A4) &= ~0xF0u;
    WGPIPE_B = 8;
    WGPIPE_B = 0x20;
    WGPIPE_W = W(gx + 0x5A4);
    WGPIPE_B = 0x10;
    WGPIPE_W = 0x1006;
    WGPIPE_W = 0;
    WGPIPE_B = 0x61;
    WGPIPE_W = 0x23000000u;
    WGPIPE_B = 0x61;
    WGPIPE_W = 0x24000000u;
    WGPIPE_B = 0x61;
    WGPIPE_W = 0x67000000u;
    func_800A8334(0);
    func_800A7DC0(2);
    func_800A99AC();
    return FIFO;
}
}
