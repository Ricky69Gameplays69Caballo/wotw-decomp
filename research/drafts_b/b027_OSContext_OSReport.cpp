// UNVERIFIED draft. Dolphin OS context handling + console output:
//   __OSSaveFPUContext (0x8008A268), OSSetCurrentContext (0x8008A398), OSSaveContext (0x8008A400), OSLoadContext (0x8008A480),
//   OSInitContext (0x8008A584), OSDumpContext (0x8008A640), (0x8008A8E8 FPU-owner switch tail), __OSContextInit (0x8008A96C),
//   OSReport (0x8008A9B4), OSPanic (0x8008AA34).
#include "H_common.h"
extern "C" {

struct OSContext {
    uint32_t gpr[32];        // +0x000
    uint32_t cr, lr, ctr, xer;   // +0x080 .. +0x08C
    double   fpr[32];        // +0x090
    uint32_t fpscr_pad, fpscr;   // +0x190 (low word read with mtfsf)
    uint32_t srr0, srr1;     // +0x198, +0x19C
    uint16_t mode;           // +0x1A0
    uint16_t state;          // +0x1A2 : bit0 = FPRs live, bit1 = exception context
    uint32_t gqr[8];         // +0x1A4 .. (GQR0 at +0x1A4)
    double   psf[32];        // +0x1C8 paired-single halves
};

#define CURRENT_CONTEXT_PHYS  U32(0x800000C0u)
#define CURRENT_CONTEXT       U32(0x800000D4u)
#define FPU_CONTEXT           U32(0x800000D8u)

// ---- __OSSaveFPUContext(context = r5): stfd f0..f31 -> +0x90.., mffs -> +0x190; with HID2[PSE] also psq_st ps0..31 -> +0x1C8..; state |= 1
void __OSSaveFPUContext(uint32_t unused3, uint32_t unused4, OSContext *c) {
    c->state |= 1;
    for (unsigned i = 0; i < 32; ++i) c->fpr[i] = fpr[i];
    c->fpscr_pad = 0; *reinterpret_cast<double *>(&c->fpscr_pad) = mffs();
    fpr[0] = c->fpr[0];
    if (((mfspr(0x398) >> 29) & 1u) != 0u) for (unsigned i = 0; i < 32; ++i) psq_st(i, &c->psf[i], 0, 0);
}

// ---- OSSetCurrentContext(context = r3)
void OSSetCurrentContext(OSContext *context) {
    CURRENT_CONTEXT = reinterpret_cast<uint32_t>(context);
    CURRENT_CONTEXT_PHYS = reinterpret_cast<uint32_t>(context) & 0x3FFFFFFFu;
    if (FPU_CONTEXT == reinterpret_cast<uint32_t>(context)) {
        context->srr1 |= 0x2000;                       // FPU stays enabled for the owner
        mtmsr(mfmsr() | 2u);
    } else {
        context->srr1 &= ~0x2000u;                     // lazily saved: FP unavailable
        mtmsr((mfmsr() & ~0x2000u) | 2u);
        isync();
    }
}

// ---- OSSaveContext(context = r3): setjmp-like save of the non-volatile state; returns 0
int OSSaveContext(OSContext *c) {
    for (unsigned i = 13; i < 32; ++i) c->gpr[i] = gpr_value(i);
    for (unsigned q = 1; q <= 7; ++q) c->gqr[q] = mfspr(0x390 + q);
    c->cr = mfcr(); c->lr = mflr(); c->srr0 = mflr(); c->srr1 = mfmsr(); c->ctr = mfctr(); c->xer = mfxer();
    c->gpr[1] = r1; c->gpr[2] = r2;
    c->gpr[3] = 1;                                     // OSLoadContext makes OSSaveContext appear to return 1
    return 0;
}

// ---- OSLoadContext(context = r3): restores GPRs (r5..r31 when the exception flag is set, else r13..r31), SPRs and `rfi`s into srr0
void OSLoadContext(OSContext *c) {
    if (c->srr0 > 0x8008A460u + 0x0u && c->srr0 < 0x8008A46Cu) c->srr0 = 0x8008A460u;     // clamp a PC inside OSSaveContext's tail to its start (0x80090000-0x4FA0 .. -0x4F94)
    gpr[0] = c->gpr[0]; gpr[1] = c->gpr[1]; gpr[2] = c->gpr[2];
    if (c->state & 2u) { c->state &= ~2u; load_gprs(5, c); }       // exception context: r5..r31
    else               { load_gprs(13, c); }                       // plain context: r13..r31
    for (unsigned q = 1; q <= 7; ++q) mtspr(0x390 + q, c->gqr[q]);
    mtcrf(0xFF, c->cr); mtlr(c->lr); mtctr(c->ctr); mtxer(c->xer);
    mtmsr(mfmsr() & ~0x8002u);                        // EE and RI off
    mtspr(0x1A, c->srr0); mtspr(0x1B, c->srr1);
    gpr[4] = c->gpr[4]; gpr[3] = c->gpr[3];
    rfi();
}

// ---- OSInitContext(context = r3, pc = r4, sp = r5): fresh context with MSR 0x9032 and zeroed registers; r2/r13 inherit the caller's
void OSInitContext(OSContext *c, uint32_t pc, uint32_t sp) {
    c->srr0 = pc; c->gpr[1] = sp; c->srr1 = 0x9032;
    c->cr = 0; c->xer = 0; c->gpr[2] = r2; c->gpr[13] = r13;
    for (unsigned i = 3; i < 32; ++i) if (i != 13) c->gpr[i] = 0;      // r3..r31 except r13
    c->gpr[0] = c->gpr[0];                                             // (r0 and r1 as above)
    c->state_word_1A4 = 0; for (unsigned q = 1; q <= 7; ++q) c->gqr[q] = 0;
    OSClearContext(c);                                                 // tail-branch to 0x8008A560
}

// ---- OSDumpContext(context = r3): prints the register file with OSReport
void OSDumpContext(OSContext *c) {
    const char *t = reinterpret_cast<const char *>(0x80184DE0u);
    OSReport(t, c);                                                    // "------------------------- Context 0x%08x -------------------------\n"
    for (unsigned i = 0; i < 16; ++i) OSReport(t + 0x44, i, c->gpr[i], c->gpr[i], i + 16, c->gpr[i + 16]);   // "r%-2d  = 0x%08x %12d    r%-2d  = 0x%08x %12d\n"
    OSReport(t + 0x74, c->lr, c->cr);                                  // "LR   = 0x%08x                   CR   = 0x%08x\n"
    OSReport(t + 0xA4, c->srr0, c->srr1);                              // "SRR0 = 0x%08x                   SRR1 = 0x%08x\n"
    OSReport(t + 0xD4);                                                // "\nGQRs----------\n"
    for (unsigned i = 0; i < 4; ++i) OSReport(t + 0xE8, i, c->gqr[i], i + 4, c->gqr[i + 4]);   // "gqr%d \t= 0x%08x \t gqr%d\t= 0x%08x\n"
    if (c->state & 1u) {                                               // FPRs are live in the context
        const int enabled = OSDisableInterrupts();
        OSContext *previous = reinterpret_cast<OSContext *>(CURRENT_CONTEXT);
        OSContext scratch; scratch.mode = 0; scratch.state = 0;        // local dummy context for the duration of the print
        if (FPU_CONTEXT == reinterpret_cast<uint32_t>(&scratch)) FPU_CONTEXT = 0;
        OSSetCurrentContext(&scratch);
        OSReport(t + 0x10C);                                           // "\n\nFPRs----------\n"
        for (unsigned i = 0; i < 32; i += 2)                           // two doubles per line, printed through the double formatter (0x8007FF04)
            OSReport(t + 0x120, i, format_double(c->fpr[i]), i + 1, format_double(c->fpr[i + 1]));
        OSReport(t + 0x13C);                                           // "\n\nPSFs----------\n"
        for (unsigned i = 0; i < 32; i += 2)
            OSReport(t + 0x150, i, format_double(c->psf[i]), i + 1, format_double(c->psf[i + 1]));
        if (FPU_CONTEXT == reinterpret_cast<uint32_t>(&scratch)) FPU_CONTEXT = 0;
        OSSetCurrentContext(previous);
        OSRestoreInterrupts(enabled);
    }
    OSReport(t + 0x170);                                               // "\nAddress:      Back Chain    LR Save\n"
    uint32_t frame = c->gpr[1];
    for (unsigned depth = 0; frame != 0 && frame != 0xFFFF0000u && depth <= 16; ++depth) {
        OSReport(t + 0x198, frame, U32(frame), U32(frame + 4));        // "0x%08x:   0x%08x    0x%08x\n"
        frame = U32(frame);
    }
}

// ---- 0x8008A8E8 (tail used by the FP-unavailable exception): enable the FPU for `context` (r4) and make it the owner
void asm_region_8008A8E8(OSContext *context) {
    mtmsr(mfmsr() | 0x2000u);
    mtspr(0x1B, context->srr1 | 0x2000u);
    const uint32_t previous_owner = FPU_CONTEXT;
    FPU_CONTEXT = reinterpret_cast<uint32_t>(context);
    if (previous_owner != reinterpret_cast<uint32_t>(context)) {
        if (previous_owner != 0) __OSSaveFPUContext(0, 0, reinterpret_cast<OSContext *>(previous_owner));
        __OSLoadFPUContext(0, context);
    }
    mtcrf(0xFF, context->cr); mtlr(context->lr); mtspr(0x1A, context->srr0); mtctr(context->ctr); mtxer(context->xer);
    context->state &= ~2u;
    gpr[5] = context->gpr[5]; gpr[3] = context->gpr[3]; gpr[4] = context->gpr[4];
    rfi();
}

// ---- __OSContextInit (72 B): installs the FPU-unavailable handler for exception 7 and clears the FPU owner
void __OSContextInit(void) {
    reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x80088E08u)(7, 0x80090000u - 0x5718u);     // __OSSetExceptionHandler(7, FPEnabledHandler)
    FPU_CONTEXT = 0;
    reinterpret_cast<void (*)(const char *)>(0x800928ACu)(reinterpret_cast<const char *>(0x80184F94u));   // DBPrintf("FPU-unavailable handler installed\n")
}

// ---- OSReport(format, ...) : va_list for the vararg registers, then the formatter/output hook 0x800C87D8 (vprintf-like)
void OSReport(const char *format, ...) {
    va_list_tag ap = {0x01, 0x00, /*overflow*/ caller_frame + 0x80, /*regs*/ frame + 8};      // gpr=1 (format consumed), fpr=0
    reinterpret_cast<void (*)(const char *, va_list_tag *)>(0x800C87D8u)(format, &ap);
}

// ---- OSPanic(file, line, format, ...) : formats the message, prints "file:line", the message, a stack walk, then PPCHalt
void OSPanic(const char *file, int line, const char *format, ...) {
    const char *t = reinterpret_cast<const char *>(0x80184FB8u);
    OSDisableInterrupts();
    va_list_tag ap = {0x03, 0x00, caller_frame + 0x98, frame + 8};                          // gpr=3: file, line, format consumed
    reinterpret_cast<void (*)(const char *, va_list_tag *)>(0x800C87D8u)(format, &ap);      // the message itself
    OSReport(t, file, line);                                                                 // " in \"%s\" on line %d.\n"
    OSReport(t + 0x18);                                                                      // "\nAddress:      Back Chain    LR Save\n"
    uint32_t frame_ptr = reinterpret_cast<uint32_t (*)(void)>(0x8008A558u)();                // OSGetStackPointer
    for (unsigned depth = 0; frame_ptr != 0 && frame_ptr != 0xFFFF0000u && depth <= 16; ++depth) {
        OSReport(t + 0x40, frame_ptr, U32(frame_ptr), U32(frame_ptr + 4));
        frame_ptr = U32(frame_ptr);
    }
    reinterpret_cast<void (*)(void)>(0x80088400u)();                                         // PPCHalt
}
}
