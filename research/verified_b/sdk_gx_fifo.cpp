// Dolphin SDK GXFifo.c (0x800A3B3C..0x800A41B0, minus the separately verified register helpers): the CP interrupt
// handler (high / low watermark and breakpoint), GXInitFifoBase, GXInitFifoPtrs, GXSetCPUFifo, GXSetGPFifo,
// GXSetBreakPtCallback, __GXFifoInit and GXSetCurrentGXThread. GXFifoObj: base +0, top +4, size +8, hiWatermark +0xC,
// loWatermark +0x10, rdPtr +0x14, wrPtr +0x18, count +0x1C. SDA: __GXData -0x68F8 (cpEnable +8, cpStatus +0xC),
// __cpReg -0x7684, __piReg -0x7688, CPUFifo -0x76C0, GPFifo -0x76BC, __GXCurrentThread -0x76B8, GXOverflowSuspendInProgress
// -0x76B0, BreakPointCB -0x76AC, __GXOverflowCount -0x76A8, CPGPLinked (byte) -0x76B4.
#include <stdint.h>

#define SDA(off) (*(volatile uint32_t *)(0x802613A0u - (off)))
#define SDAB(off) (*(volatile uint8_t *)(0x802613A0u - (off)))
#define GX SDA(0x68F8)
#define CPREG SDA(0x7684)
#define PIREG SDA(0x7688)
#define CPUFifo SDA(0x76C0)
#define GPFifo SDA(0x76BC)
#define CurThread SDA(0x76B8)
#define OverflowSuspend SDA(0x76B0)
#define BreakPointCB SDA(0x76AC)
#define OverflowCount SDA(0x76A8)
#define CPGPLinked SDAB(0x76B4)
#define H(a) (*(volatile uint16_t *)(uint32_t)(a))
#define W(a) (*(volatile uint32_t *)(uint32_t)(a))

typedef void (*CBFn)(void);

extern "C" {
int func_8008B060(void);                         // OSDisableInterrupts
int func_8008B088(int level);                    // OSRestoreInterrupts
void func_8008A560(void *ctx);                   // OSClearContext
void func_8008A398(void *ctx);                   // OSSetCurrentContext
void func_8008D9C8(uint32_t thread);             // OSResumeThread
void func_8008DC50(uint32_t thread);             // OSSuspendThread
uint32_t func_8008CFF8(void);                    // OSGetCurrentThread
void func_8008B0AC(int irq, uint32_t handler);   // __OSSetInterruptHandler
void func_8008B4B0(uint32_t mask);               // __OSUnmaskInterrupts
void func_800883F8(void);                        // PPCSync
void func_800A3D4C(uint32_t fifo, uint32_t hi, uint32_t lo);   // GXInitFifoLimits
void func_800A4088(void);                        // __GXFifoReadEnable
void func_800A40AC(void);                        // __GXFifoReadDisable
void func_800A40D0(int link);                    // __GXFifoLink
void func_800A4104(int hi, int lo);              // __GXWriteFifoIntEnable
void func_800A4134(int hi, int lo);              // __GXWriteFifoIntReset

void func_800A3B3C(int16_t irq, uint32_t context) {   // GXCPInterruptHandler
    uint8_t ctx[0x2C8];
    uint32_t gx = GX;
    W(gx + 0xC) = H(CPREG);
    if (((W(gx + 8) >> 3) & 1) && ((W(gx + 0xC) >> 1) & 1)) {
        func_8008D9C8(CurThread);
        OverflowSuspend = 0;
        func_800A4134(1, 1);
        func_800A4104(1, 0);
    }
    gx = GX;
    if (((W(gx + 8) >> 2) & 1) && (W(gx + 0xC) & 1)) {
        OverflowCount += 1;
        func_800A4104(0, 1);
        func_800A4134(1, 0);
        OverflowSuspend = 1;
        func_8008DC50(CurThread);
    }
    gx = GX;
    uint32_t en = W(gx + 8);
    if (((en >> 5) & 1) && ((W(gx + 0xC) >> 4) & 1)) {
        W(gx + 8) = en & ~0x20u;
        H(CPREG + 2) = (uint16_t)W(gx + 8);
        if (BreakPointCB) {
            func_8008A560(ctx);
            func_8008A398(ctx);
            ((CBFn)BreakPointCB)();
            func_8008A560(ctx);
            func_8008A398((void *)context);
        }
    }
}

void func_800A3CDC(uint32_t fifo, uint32_t rd, uint32_t wr) {   // GXInitFifoPtrs
    int level = func_8008B060();
    W(fifo + 0x14) = rd;
    W(fifo + 0x18) = wr;
    W(fifo + 0x1C) = wr - rd;
    if ((int32_t)W(fifo + 0x1C) < 0)
        W(fifo + 0x1C) += W(fifo + 8);
    func_8008B088(level);
}

void func_800A3C70(uint32_t fifo, uint32_t base, uint32_t size) {   // GXInitFifoBase
    W(fifo) = base;
    W(fifo + 4) = base + size - 4;
    W(fifo + 8) = size;
    W(fifo + 0x1C) = 0;
    func_800A3D4C(fifo, size - 0x4000, (size >> 1) & 0x7FFFFFE0u);
    func_800A3CDC(fifo, base, base);
}

static inline void setPI(uint32_t fifo) {
    W(PIREG + 0xC) = W(fifo) & 0x3FFFFFFF;
    W(PIREG + 0x10) = W(fifo + 4) & 0x3FFFFFFF;
    W(PIREG + 0x14) = W(fifo + 0x18) & 0x03FFFFE0u;
}

void func_800A3D58(uint32_t fifo) {   // GXSetCPUFifo
    int level = func_8008B060();
    CPUFifo = fifo;
    if (fifo == GPFifo) {
        setPI(fifo);
        CPGPLinked = 1;
        func_800A4134(1, 1);
        func_800A4104(1, 0);
        func_800A40D0(1);
    } else {
        if (CPGPLinked) {
            func_800A40D0(0);
            CPGPLinked = 0;
        }
        func_800A4104(0, 0);
        setPI(fifo);
    }
    func_800883F8();
    func_8008B088(level);
}

void func_800A3E80(uint32_t fifo) {   // GXSetGPFifo
    int level = func_8008B060();
    func_800A40AC();
    func_800A4104(0, 0);
    GPFifo = fifo;
    H(CPREG + 0x20) = (uint16_t)W(fifo);
    H(CPREG + 0x24) = (uint16_t)W(fifo + 4);
    H(CPREG + 0x30) = (uint16_t)W(fifo + 0x1C);
    H(CPREG + 0x34) = (uint16_t)W(fifo + 0x18);
    H(CPREG + 0x38) = (uint16_t)W(fifo + 0x14);
    H(CPREG + 0x28) = (uint16_t)W(fifo + 0xC);
    H(CPREG + 0x2C) = (uint16_t)W(fifo + 0x10);
    H(CPREG + 0x22) = (uint16_t)((W(fifo) >> 16) & 0x3FFF);
    H(CPREG + 0x26) = (uint16_t)((W(fifo + 4) >> 16) & 0x3FFF);
    H(CPREG + 0x32) = (uint16_t)((int32_t)W(fifo + 0x1C) >> 16);
    H(CPREG + 0x36) = (uint16_t)((W(fifo + 0x18) >> 16) & 0x3FFF);
    H(CPREG + 0x3A) = (uint16_t)((W(fifo + 0x14) >> 16) & 0x3FFF);
    H(CPREG + 0x2A) = (uint16_t)(W(fifo + 0xC) >> 16);
    H(CPREG + 0x2E) = (uint16_t)(W(fifo + 0x10) >> 16);
    func_800883F8();
    if (CPUFifo == GPFifo) {
        CPGPLinked = 1;
        func_800A4104(1, 0);
        func_800A40D0(1);
    } else {
        CPGPLinked = 0;
        func_800A4104(0, 0);
        func_800A40D0(0);
    }
    func_800A4134(1, 1);
    func_800A4088();
    func_8008B088(level);
}

uint32_t func_800A3FF8(uint32_t cb) {   // GXSetBreakPtCallback
    uint32_t old = BreakPointCB;
    int level = func_8008B060();
    BreakPointCB = cb;
    func_8008B088(level);
    return old;
}

void func_800A403C(void) {   // __GXFifoInit
    func_8008B0AC(0x11, 0x800A3B3Cu);
    func_8008B4B0(0x4000);
    CurThread = func_8008CFF8();
    OverflowSuspend = 0;
    CPUFifo = 0;
    GPFifo = 0;
}

uint32_t func_800A4164(void) {   // GXSetCurrentGXThread
    int level = func_8008B060();
    uint32_t old = CurThread;
    CurThread = func_8008CFF8();
    func_8008B088(level);
    return old;
}
}
