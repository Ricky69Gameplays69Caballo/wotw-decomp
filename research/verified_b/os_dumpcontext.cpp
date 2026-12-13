// Dolphin OS OSContext.c: OSDumpContext (0x8008A640). (OSSwitchFPUContext, the assembly routine that follows at 0x8008A8E8, is in asm/.)
#include <stdint.h>
extern "C" {

struct OSContext {
    uint32_t gpr[32];        // +0x000
    uint32_t cr;             // +0x080
    uint32_t lr;             // +0x084
    uint32_t ctr;            // +0x088
    uint32_t xer;            // +0x08C
    double fpr[32];          // +0x090
    uint32_t fpscr_pad;      // +0x190
    uint32_t fpscr;          // +0x194
    uint32_t srr0;           // +0x198
    uint32_t srr1;           // +0x19C
    uint16_t mode;           // +0x1A0
    uint16_t state;          // +0x1A2
    uint32_t gqr[8];         // +0x1A4
    uint32_t psf_pad;        // +0x1C4
    double psf[32];          // +0x1C8
};

void func_8008A9B4(const char *fmt, ...);    // OSReport
int func_8008B060(void);                     // OSDisableInterrupts
int func_8008B088(int);                      // OSRestoreInterrupts
void func_8008A398(OSContext *);             // OSSetCurrentContext
uint32_t func_8007FF04(double);              // __cvt_fp2unsigned

#define OSReport func_8008A9B4
#define STR(off) ((const char *)(0x80184DE0u + (off)))
#define __OSCurrentContext (*reinterpret_cast<OSContext **>(0x800000D4u))
#define __OSFPUContext (*reinterpret_cast<OSContext **>(0x800000D8u))

static inline void ClearContext(OSContext *context) {     // OSClearContext, inlined by the original
    context->mode = 0;
    context->state = 0;
    if (context == __OSFPUContext) __OSFPUContext = 0;
}

void OSDumpContext(OSContext *context) {
    uint32_t i;
    uint32_t *p;

    OSReport(STR(0x0), context);
    for (i = 0; i < 16; ++i)
        OSReport(STR(0x44), i, context->gpr[i], context->gpr[i], i + 16, context->gpr[i + 16], context->gpr[i + 16]);
    OSReport(STR(0x74), context->lr, context->cr);
    OSReport(STR(0xA4), context->srr0, context->srr1);
    OSReport(STR(0xD4));
    for (i = 0; i < 4; ++i) OSReport(STR(0xE8), i, context->gqr[i], i + 4, context->gqr[i + 4]);

    if (context->state & 1) {
        OSContext *currentContext;
        OSContext fpuContext;
        int enabled;

        enabled = func_8008B060();
        currentContext = __OSCurrentContext;
        ClearContext(&fpuContext);
        func_8008A398(&fpuContext);
        OSReport(STR(0x10C));
        for (i = 0; i < 32; i += 2) {
            uint32_t b = func_8007FF04(context->fpr[i + 1]);
            uint32_t a = func_8007FF04(context->fpr[i]);
            OSReport(STR(0x120), i, a, i + 1, b);
        }
        OSReport(STR(0x13C));
        for (i = 0; i < 32; i += 2) {
            uint32_t b = func_8007FF04(context->psf[i + 1]);
            uint32_t a = func_8007FF04(context->psf[i]);
            OSReport(STR(0x150), i, a, i + 1, b);
        }
        ClearContext(&fpuContext);
        func_8008A398(currentContext);
        func_8008B088(enabled);
    }

    OSReport(STR(0x170));
    for (i = 0, p = (uint32_t *)context->gpr[1]; p && (uint32_t)p != 0xFFFFFFFF && i++ < 16; p = (uint32_t *)*p)
        OSReport(STR(0x198), p, p[0], p[1]);
}
}
