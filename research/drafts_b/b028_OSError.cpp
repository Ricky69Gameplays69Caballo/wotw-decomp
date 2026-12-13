// UNVERIFIED draft. func_8008AB60 = OSSetErrorHandler (0x8008AB60, 536 B) and func_8008AD78 = __OSUnhandledException (0x8008AD78, 744 B).
#include "H_common.h"
extern "C" {

typedef void (*OSErrorHandler)(uint16_t error, OSContext *context, uint32_t dsisr, uint32_t dar, ...);
static OSErrorHandler *const kErrorTable = reinterpret_cast<OSErrorHandler *>(0x801D6650u);   // 17 entries at lis(-0x7fe1) - 0x29B0 (0x801D6650)

// ---- OSSetErrorHandler(error = r3 (low 16 bits), handler = r4) : returns the previous handler
// Error 16 is "floating point exception": installing (non-NULL) or clearing a handler there also flips the FP exception enables
// (MSR FE0/FE1 = 0x900 and FPSCR enable bits) of every thread's context (thread chain at 0x800000DC, next link at thread+0x2FC).
OSErrorHandler OSSetErrorHandler(uint16_t error, OSErrorHandler handler) {
    const int enabled = reinterpret_cast<int (*)(void)>(0x8008B060u)();                 // OSDisableInterrupts
    OSErrorHandler previous = kErrorTable[error];
    kErrorTable[error] = handler;
    if (error == 16) {
        uint32_t msr = reinterpret_cast<uint32_t (*)(void)>(0x800883C0u)();             // read MSR
        reinterpret_cast<void (*)(uint32_t)>(0x800883C8u)(msr | 0x2000u);               // enable FP so FPSCR can be touched
        uint32_t fpscr = reinterpret_cast<uint32_t (*)(void)>(0x80088444u)();            // read FPSCR image
        const uint32_t mask = 0x6006F8FFu;                                                // FPSCR bits kept after a mode change (0x60060000 - 0x701)
        if (handler != nullptr) {
            for (uint32_t t = U32(0x800000DCu); t != 0; t = U32(t + 0x2FC)) {            // every thread
                U32(t + 0x19C) |= 0x900;                                                 // context MSR: FE0|FE1 (precise FP exceptions)
                uint16_t &state = *reinterpret_cast<uint16_t *>(t + 0x1A2);
                if (!(state & 1u)) {                                                     // thread has no live FP context: give it a clean one
                    state |= 1u;
                    for (unsigned i = 0; i < 32; ++i) { U32(t + 0x90 + 8 * i) = 0xFFFFFFFFu; U32(t + 0x94 + 8 * i) = 0xFFFFFFFFu; U32(t + 0x1C8 + 8 * i) = 0xFFFFFFFFu; U32(t + 0x1CC + 8 * i) = 0xFFFFFFFFu; }   // fill fprs/ps with NaN
                    U32(t + 0x194) = 4;
                }
                U32(t + 0x194) = (U32(t + 0x194) | (U32(0x802613A0u - 0x7EB0u) & 0xF8u)) & mask;          // FPSCR image enable bits
            }
            fpscr |= (U32(0x802613A0u - 0x7EB0u) & 0xF8u);
            msr |= 0x900u;
        } else {
            for (uint32_t t = U32(0x800000DCu); t != 0; t = U32(t + 0x2FC)) {
                U32(t + 0x19C) &= ~0x900u;
                U32(t + 0x194) = (U32(t + 0x194) & 0xFFFFFFF7u & 0xFFFFFF07u) & mask;
            }
            fpscr &= 0xFFFFFF07u;
            msr &= ~0x900u;
        }
        reinterpret_cast<void (*)(uint32_t)>(0x80088464u)(fpscr & mask);                 // write FPSCR
        reinterpret_cast<void (*)(uint32_t)>(0x800883C8u)(msr);                          // write MSR
    }
    reinterpret_cast<void (*)(int)>(0x8008B088u)(enabled);                               // OSRestoreInterrupts
    return previous;
}

// ---- __OSUnhandledException(exception = r3, context = r4, dsisr = r5, dar = r6) : dispatch to the user error handler, or print a crash report and halt
void __OSUnhandledException(uint8_t exception, OSContext *context, uint32_t dsisr, uint32_t dar) {
    const char *t = reinterpret_cast<const char *>(0x80184FB8u);                          // message table
    typedef void (*Report)(const char *, ...);
    const Report report = reinterpret_cast<Report>(0x8008A9B4u);
    const uint64_t time = reinterpret_cast<uint64_t (*)(void)>(0x8008E848u)();             // OSGetTime snapshot (r28:r29)

    if (!(context->srr1 & 2u)) {                                                            // exception happened with RI clear: unrecoverable
        report(t + 0x5C, exception);                                                        // "Non-recoverable Exception %d"
    } else {
        if (exception == 6 && (context->srr1 & 0x00100000u) && U32(0x801D6650u + 0x40) != 0) {   // FP exception: precise enabled and a handler for error 16
            const int ie = reinterpret_cast<uint32_t (*)(void)>(0x800883C0u)();
            reinterpret_cast<void (*)(uint32_t)>(0x800883C8u)(ie | 0x2000u);
            if (FPU_CONTEXT != 0) __OSSaveFPUContext_wrapper(FPU_CONTEXT);                  // 0x8008A390
            const uint32_t fpscr = reinterpret_cast<uint32_t (*)(void)>(0x80088444u)();
            reinterpret_cast<void (*)(uint32_t)>(0x80088464u)(fpscr & 0x6006F8FFu);
            reinterpret_cast<void (*)(uint32_t)>(0x800883C8u)(ie);
            if (FPU_CONTEXT == reinterpret_cast<uint32_t>(context)) {
                reinterpret_cast<void (*)(void)>(0x8008D004u)();                            // OSDisableScheduler
                kErrorTable[16](16, context, dsisr, dar);                                   // call the user's FP error handler
                context->srr1 &= ~0x2000u;
                FPU_CONTEXT = 0;
                U32(reinterpret_cast<uint32_t>(context) + 0x194) &= 0x6006F8FFu;
                reinterpret_cast<void (*)(void)>(0x8008D044u)();                            // OSEnableScheduler
                reinterpret_cast<void (*)(void)>(0x8008D510u)();                            // __OSReschedule
            } else {
                context->srr1 &= ~0x2000u; FPU_CONTEXT = 0;
            }
            reinterpret_cast<void (*)(OSContext *)>(0x8008A480u)(context);                  // OSLoadContext
        }
        OSErrorHandler handler = kErrorTable[exception];
        if (handler != nullptr) {
            reinterpret_cast<void (*)(void)>(0x8008D004u)();
            handler(exception, context, dsisr, dar);
            reinterpret_cast<void (*)(void)>(0x8008D044u)();
            reinterpret_cast<void (*)(void)>(0x8008D510u)();
            reinterpret_cast<void (*)(OSContext *)>(0x8008A480u)(context);
        }
        if (exception == 8) reinterpret_cast<void (*)(OSContext *)>(0x8008A480u)(context);  // system call: just resume
        report(t + 0x7C, exception);                                                        // "Unhandled Exception %d"
    }
    report(reinterpret_cast<const char *>(0x802613A0u - 0x7EACu));                           // newline
    reinterpret_cast<void (*)(OSContext *)>(0x8008A640u)(context);                           // OSDumpContext
    report(t + 0x94, dsisr, dar);                                                            // "\nDSISR = 0x%08x                   DAR  = 0x%08x\n"
    report(t + 0xC8, static_cast<uint32_t>(time), static_cast<uint32_t>(time >> 32));         // "TB = 0x%016llx\n"
    switch (exception) {
    case 0:  report(t + 0xD8,  context->srr0, dar);  break;                                   // "\nInstruction at 0x%x (read from SRR0) attempted to access invalid address 0x%x (read from DAR)\n"
    case 2:  report(t + 0x138, context->srr0);       break;                                   // "\nAttempted to fetch instruction from invalid address 0x%x (read from SRR0)\n"
    case 3:  report(t + 0x184, context->srr0, dar);  break;                                   // "\nInstruction at 0x%x (read from SRR0) attempted to access unaligned address 0x%x (read from DAR)\n"
    case 5:  report(t + 0x1E8, context->srr0, dar);  break;                                   // "\nInstruction at 0x%x (read from SRR0) attempted to access invalid address 0x%x (read from DAR)\n"
    case 15: {                                                                                // memory-protection error: dump the MEM registers
        report(reinterpret_cast<const char *>(0x802613A0u - 0x7EACu));
        report(t + 0x248, U16(0xCC005030u), U16(0xCC005032u));                                // "AI DMA Address =   0x%04x%04x\n"
        report(t + 0x268, U16(0xCC005020u), U16(0xCC005022u));                                // "ARAM DMA Address = 0x%04x%04x\n"
        report(t + 0x288, U32(0xCC006014u));                                                  // "DI DMA Address =   0x%08x\n"
        break; }
    default: break;
    }
    report(t + 0x2A4, S16(0x802613A0u - 0x7998u), U32(0x802613A0u - 0x799Cu), U32(0x802613A0u - 0x7990u), U32(0x802613A0u - 0x798Cu));   // last-run info
    reinterpret_cast<void (*)(void)>(0x80088400u)();                                         // PPCHalt
}
}
