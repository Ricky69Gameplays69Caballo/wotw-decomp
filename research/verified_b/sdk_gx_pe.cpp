// Dolphin SDK GXMisc.c / GXPixel peeks (0x800A565C..0x800A5CF4, minus the separately verified pokes): GXFlush,
// __GXAbort, GXSetDrawSync, GXDrawDone, GXPeekARGB, GXPokeARGB, GXSetDrawSyncCallback, GXTokenInterruptHandler,
// GXSetDrawDoneCallback, GXFinishInterruptHandler and __GXPEInit. The write-gather pipe is 0xCC008000, the EFB
// 0xC8000000. SDA: __GXData -0x68F8 (abtWaitPECopy byte +0x5AA, dirtyState +0x5AC, bpSentNot u16 +2), __peReg -0x7680,
// __memReg -0x767C, TokenCB -0x76A0, DrawDoneCB -0x769C, DrawDone (byte) -0x7698, FinishQueue -0x7694.
#include <stdint.h>

#define SDA(off) (*(volatile uint32_t *)(0x802613A0u - (off)))
#define SDAB(off) (*(volatile uint8_t *)(0x802613A0u - (off)))
#define GX SDA(0x68F8)
#define PEREG SDA(0x7680)
#define MEMREG SDA(0x767C)
#define TokenCB SDA(0x76A0)
#define DrawDoneCB SDA(0x769C)
#define DrawDone SDAB(0x7698)
#define FINISH_QUEUE (0x802613A0u - 0x7694)
#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define H(a) (*(volatile uint16_t *)(uint32_t)(a))
#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define WGPIPE_B (*(volatile uint8_t *)0xCC008000u)
#define WGPIPE_W (*(volatile uint32_t *)0xCC008000u)

typedef void (*TokenFn)(uint16_t token);
typedef void (*CBFn)(void);

extern "C" {
int func_8008B060(void);                         // OSDisableInterrupts
int func_8008B088(int level);                    // OSRestoreInterrupts
void func_8008A560(void *ctx);                   // OSClearContext
void func_8008A398(void *ctx);                   // OSSetCurrentContext
int64_t func_8008E848(void);                     // OSGetTime
void func_8008DDC0(uint32_t queue);              // OSSleepThread
void func_8008DEAC(uint32_t queue);              // OSWakeupThread
void func_8008CFE8(uint32_t queue);              // OSInitThreadQueue
void func_8008B0AC(int irq, uint32_t handler);   // __OSSetInterruptHandler
void func_8008B4B0(uint32_t mask);               // __OSUnmaskInterrupts
void func_800883F8(void);                        // PPCSync
uint32_t func_800A41B0(void);                    // GXGetGPFifo
void func_800A5CF4(void);                        // __GXSetDirtyState

void func_800A565C(void) {   // GXFlush
    if (W(GX + 0x5AC))
        func_800A5CF4();
    for (int i = 0; i < 8; i++)
        WGPIPE_W = 0;
    func_800883F8();
}

static inline uint32_t readReqCount(void) {
    uint32_t old = H(MEMREG + 0x4E), hi, lo;
    for (;;) {
        hi = H(MEMREG + 0x4E);
        lo = H(MEMREG + 0x50);
        if (hi == old)
            break;
        old = hi;
    }
    return (hi << 16) | lo;
}

static inline void waitTicks(int64_t n) {
    int64_t start = func_8008E848();
    while (func_8008E848() - start <= n) {
    }
}

void func_800A56B8(void) {   // __GXAbort
    if (B(GX + 0x5AA) && func_800A41B0()) {
        uint32_t count = readReqCount();
        for (;;) {
            waitTicks(8);
            uint32_t now = readReqCount();
            if (now == count)
                break;
            count = now;
        }
    }
    W(0xCC003018u) = 1;
    waitTicks(50);
    W(0xCC003018u) = 0;
    waitTicks(5);
}

void func_800A5824(uint32_t token) {   // GXSetDrawSync
    token &= 0xFFFF;
    int level = func_8008B060();
    WGPIPE_B = 0x61;
    WGPIPE_W = 0x48000000u | token;
    WGPIPE_B = 0x61;
    WGPIPE_W = 0x47000000u | token;
    func_800A565C();
    func_8008B088(level);
    H(GX + 2) = 0;
}

void func_800A58E4(void) {   // GXDrawDone
    int level = func_8008B060();
    WGPIPE_B = 0x61;
    WGPIPE_W = 0x45000002u;
    func_800A565C();
    DrawDone = 0;
    func_8008B088(level);
    level = func_8008B060();
    while (!DrawDone)
        func_8008DDC0(FINISH_QUEUE);
    func_8008B088(level);
}

static inline uint32_t efb(uint32_t x, uint32_t y) {
    return 0xC8000000u | (((x & 0xFFFF) << 2) & 0xFFC) | ((y << 12) & 0x3FF000);
}

void func_800A5AAC(uint32_t x, uint32_t y, uint32_t color) {   // GXPeekARGB
    W(color) = W(efb(x, y));
}

void func_800A5AD0(uint32_t x, uint32_t y, uint32_t color) {   // GXPokeARGB
    W(efb(x, y)) = color;
}

uint32_t func_800A5AF0(uint32_t cb) {   // GXSetDrawSyncCallback
    uint32_t old = TokenCB;
    int level = func_8008B060();
    TokenCB = cb;
    func_8008B088(level);
    return old;
}

void func_800A5B34(int16_t irq, uint32_t context) {   // GXTokenInterruptHandler
    uint8_t ctx[0x2C8];
    uint16_t token = H(PEREG + 0xE);
    if (TokenCB) {
        func_8008A560(ctx);
        func_8008A398(ctx);
        ((TokenFn)TokenCB)(token);
        func_8008A560(ctx);
        func_8008A398((void *)context);
    }
    H(PEREG + 0xA) = (uint16_t)(H(PEREG + 0xA) | 4);
}

uint32_t func_800A5BBC(uint32_t cb) {   // GXSetDrawDoneCallback
    uint32_t old = DrawDoneCB;
    int level = func_8008B060();
    DrawDoneCB = cb;
    func_8008B088(level);
    return old;
}

void func_800A5C00(int16_t irq, uint32_t context) {   // GXFinishInterruptHandler
    uint8_t ctx[0x2C8];
    H(PEREG + 0xA) = (uint16_t)(H(PEREG + 0xA) | 8);
    DrawDone = 1;
    if (DrawDoneCB) {
        func_8008A560(ctx);
        func_8008A398(ctx);
        ((TokenFn)DrawDoneCB)(1);   // r3 still holds the 1 stored to DrawDone
        func_8008A560(ctx);
        func_8008A398((void *)context);
    }
    func_8008DEAC(FINISH_QUEUE);
}

void func_800A5C80(void) {   // __GXPEInit
    func_8008B0AC(0x12, 0x800A5B34u);
    func_8008B0AC(0x13, 0x800A5C00u);
    func_8008CFE8(FINISH_QUEUE);
    func_8008B4B0(0x2000);
    func_8008B4B0(0x1000);
    H(PEREG + 0xA) = (uint16_t)(H(PEREG + 0xA) | 0xF);
}
}
