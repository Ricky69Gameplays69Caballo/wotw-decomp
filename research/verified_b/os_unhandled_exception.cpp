// Dolphin OS OSError.c: __OSUnhandledException (0x8008AD78, named func_8008AD78 in the inventory).
#include <stdint.h>
extern "C" {

typedef int64_t OSTime;
struct OSContextView { uint8_t pad0[0x194]; uint32_t fpscr; uint32_t srr0; uint32_t srr1; };
typedef void (*OSErrorHandler)(uint32_t, OSContextView *, uint32_t, uint32_t, ...);

void func_8008A9B4(const char *fmt, ...);                     // OSReport
#define OSReport func_8008A9B4
OSTime func_8008E848(void);                                   // OSGetTime
uint32_t func_800883C0(void);                                 // PPCMfmsr
void func_800883C8(uint32_t);                                 // PPCMtmsr
uint32_t func_80088444(void);                                 // PPCMffpscr
void func_80088464(uint32_t);                                 // PPCMtfpscr
void func_8008A390(void *);                                   // OSSaveFPUContext
void func_8008D004(void);                                     // OSDisableScheduler
void func_8008D044(void);                                     // OSEnableScheduler
void func_8008D510(void);                                     // __OSReschedule
void func_8008A480(OSContextView *);                          // OSLoadContext
void func_8008A640(OSContextView *);                          // OSDumpContext
void func_80088400(void);                                     // PPCHalt

#define OSErrorTable ((OSErrorHandler *)0x801ED650u)
#define FPUContext (*reinterpret_cast<OSContextView **>(0x800000D8u))
#define STR(off) ((const char *)(0x80184FB8u + (off)))
#define NEWLINE ((const char *)(0x802613A0u - 0x7EACu))
#define LastInterrupt (*reinterpret_cast<int16_t *>(0x802613A0u - 0x7998u))
#define LastInterruptSrr0 (*reinterpret_cast<uint32_t *>(0x802613A0u - 0x799Cu))
#define LastInterruptTime (*reinterpret_cast<OSTime *>(0x802613A0u - 0x7990u))

void func_8008AD78(uint32_t exception, OSContextView *context, uint32_t dsisr, uint32_t dar) {
    OSTime now = func_8008E848();
    uint32_t msr, fpscr;
    OSErrorHandler handler;

    if (!(context->srr1 & 0x2)) {                                   /* MSR_RI clear: not recoverable */
        OSReport(STR(0x5C), exception & 0xFF);
    } else {
        if ((exception & 0xFF) == 6 && (context->srr1 & 0x00100000u) && OSErrorTable[0x10]) {   /* FP enabled exception */
            exception = 0x10;
            msr = func_800883C0();
            func_800883C8(msr | 0x2000);
            if (FPUContext != 0) func_8008A390(FPUContext);
            fpscr = func_80088444();
            func_80088464(fpscr & 0x6005F8FFu);
            func_800883C8(msr);
            if (FPUContext == context) {
                func_8008D004();
                OSErrorTable[0x10](0x10, context, dsisr, dar);
                context->srr1 &= ~0x2000u;
                FPUContext = 0;
                context->fpscr &= 0x6005F8FFu;
                func_8008D044();
                func_8008D510();
            } else {
                context->srr1 &= ~0x2000u;
                FPUContext = 0;
            }
            func_8008A480(context);
        }
        handler = OSErrorTable[exception & 0xFF];
        if (handler) {
            func_8008D004();
            handler(exception & 0xFF, context, dsisr, dar);
            func_8008D044();
            func_8008D510();
            func_8008A480(context);
        }
        if ((exception & 0xFF) == 8) func_8008A480(context);
        OSReport(STR(0x7C), exception & 0xFF);
    }
    OSReport(NEWLINE);
    func_8008A640(context);
    OSReport(STR(0x94), dsisr, dar);
    OSReport(STR(0xC8), now);
    if ((exception & 0xFF) <= 15) {
        switch (exception & 0xFF) {
        case 2: OSReport(STR(0xD8), context->srr0, dar); break;     /* DSI */
        case 3: OSReport(STR(0x138), context->srr0); break;         /* ISI */
        case 5: OSReport(STR(0x184), context->srr0, dar); break;    /* alignment */
        case 6: OSReport(STR(0x1E8), context->srr0); break;         /* program */
        case 15: {                                                  /* memory protection: dump the DMA address registers */
            volatile uint16_t *regs = (volatile uint16_t *)0xCC005000u;
            OSReport(NEWLINE);
            OSReport(STR(0x248), regs[0x30 / 2], regs[0x32 / 2]);
            OSReport(STR(0x268), regs[0x20 / 2], regs[0x22 / 2]);
            OSReport(STR(0x288), *(volatile uint32_t *)0xCC006014u);
            break;
        }
        default: break;
        }
    }
    OSReport(STR(0x2A4), (int)LastInterrupt, LastInterruptSrr0, LastInterruptTime);
    func_80088400();
}
}
