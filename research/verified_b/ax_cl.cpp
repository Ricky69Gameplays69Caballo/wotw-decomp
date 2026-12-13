// Dolphin AX AXCL.c: __AXOutFrame command-list build (0x800CAA88, func_800CAA88). Emits the DSP command list for one audio
// frame (studio setup, mode-dependent output setup, voice list, aux A / B processing, optional compressor, output buffer
// addresses, end) as 16-bit words, accumulating the estimated DSP cycle count, then flushes the list to memory.
#include <stdint.h>
extern "C" {

uint32_t func_800CB980(void);        // studio parameter block address
uint32_t func_800CC814(void);        // voice PB list head address
void func_800CA6A4(uint32_t *a);     // aux A input buffer
void func_800CA6D8(uint32_t *a);
void func_800CA6F8(uint32_t *a);     // aux A output buffer
void func_800CA714(uint32_t *a);
void func_800CA734(uint32_t *a);
void func_800CA754(uint32_t *a);
void func_800CA774(uint32_t *a);     // aux B input buffer
void func_800CA7A8(uint32_t *a);     // aux B output buffer
void func_800CA7C4(uint32_t *a);
void func_800CA7E0(uint32_t *a);
void func_80089D20(void *addr, uint32_t len);   // DCFlushRange

#define SDA(off) (*(uint32_t *)(0x802613A0u - (off)))
#define gList SDA(0x759C)
#define gCycles SDA(0x7598)
#define gMode SDA(0x7590)
#define gCompressor SDA(0x7594)
#define PUT(v) (*(uint16_t *)gList = (uint16_t)(v), gList += 2)
#define PUT32(v) (PUT((v) >> 16), PUT(v))

void func_800CAA88(uint32_t outAddr, uint32_t surroundAddr) {
    uint8_t *start = (uint8_t *)gList;
    uint32_t a;

    gCycles = 0x1A9;
    a = func_800CB980();
    PUT(0);
    PUT32(a);
    gCycles += 0x2E44;
    switch ((int32_t)gMode) {
    case 0:
        PUT(7);
        PUT32(outAddr);
        gCycles += 0x546;
        break;
    case 1:
        PUT(0x11);
        PUT32(outAddr);
        gCycles += 0x5E6;
        break;
    }
    a = func_800CC814();
    PUT(2);
    PUT32(a);
    PUT(3);
    if (gMode == 2) {
        func_800CA6A4(&a);
        if (a) {
            PUT(0x13);
            PUT32(a);
            func_800CA6D8(&a);
            PUT32(a);
            func_800CA6F8(&a);
            PUT32(a);
            func_800CA714(&a);
            PUT32(a);
            func_800CA734(&a);
            PUT32(a);
            func_800CA754(&a);
            PUT32(a);
            gCycles += 0xDED;
        }
        PUT(0x10);
        func_800CA7C4(&a);
        PUT32(a);
        func_800CA7E0(&a);
        PUT32(a);
        gCycles += 0xDED;
    } else {
        func_800CA6A4(&a);
        if (a) {
            PUT(4);
            PUT32(a);
            func_800CA6F8(&a);
            PUT32(a);
            gCycles += 0xDED;
        }
        func_800CA774(&a);
        if (a) {
            PUT(5);
            gCycles += 0xDED;
            PUT32(a);
            func_800CA7A8(&a);
            PUT32(a);
        }
    }
    if (gCompressor) {
        PUT(0x12);
        PUT(0x8000);
        PUT(0xA);
        PUT32(0x8018AAC0u);
        gCycles += 0xBB8;
    }
    PUT(0xE);
    PUT32(outAddr);
    PUT32(surroundAddr);
    gCycles += 0x2710;
    PUT(0xF);
    gCycles += 2;
    func_80089D20(start, 0x300);
}
}
