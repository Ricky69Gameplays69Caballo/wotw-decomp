// UNVERIFIED draft. func_8007E58C span 0x8007E4F8..0x8007E87C: exception entry trampolines and the register-saving handler of the
// debug link (context 0x801E4B20; SRR0/SRR1 hand-off through low memory 0x80000DE8..0x80000DF8).
#include "H_common.h"
extern "C" {
static const uint32_t kCtx = 0x801E4B20u;

// ---- 0x8007E4F8 : second exception vector trampoline. Saves r31, SRR0, CR/XER (in SPRG0/SPRG1) and SRR1 to low memory;
// when the exception came from kernel MSR bits 0x10 == (SRR1 >> 16) & 0x3F and the flag word at 0x80183A48 is zero it
// restores CR/XER/r31 and branches to 0x801ED228 (the previous handler); otherwise it falls into the common entry below.
void asm_region_8007E4F8(void) {
    U32(0x80000DF8u) = r31;  U32(0x80000DF4u) = mfspr(0x1A);
    mtspr(0x110, mfcr());    mtspr(0x111, mfxer());
    const uint32_t srr1 = mfspr(0x1B);  U32(0x80000DF0u) = srr1;
    if (((srr1 >> 16) & 0x3Fu) == 0x10u && U32(0x80183A48u & 0x0FFFFFFFu) == 0u) {
        mtcrf(0xFF, mfspr(0x110)); mtxer(mfspr(0x111)); r31 = U32(0x80000DF8u);
        goto_address(0x801ED228u);
    }
    mtcrf(0xFF, mfspr(0x110)); mtxer(mfspr(0x111));
    mtspr(0x1B, mfmsr() | 0x30u); mtspr(0x1A, 0x8007E5A8u);
    U32(0x80000DECu) = mflr(); U32(0x80000DE8u) = mflr();
    rfi();
}

// ---- 0x8007E5A8 : common handler body (runs translated, r31 := context)
//   Saves r0..r30 (stride 8 from ctx), r1 := ctx - 0x20 (private stack), CR (+0x360), MSR (+0x368),
//   calls the two state savers, reads the exception frame from low memory with interrupts masked and stores:
//   +0xF8 r31 (from 0x80000DF8), +0x358 LR, +0x370 SRR0, +0x378 SRR1 (with bits 0x600 cleared), +0x580 vector number (LR >> 8).
void asm_region_8007E5A8(void) {
    const uint32_t ctx = kCtx;
    for (unsigned i = 0; i <= 30; ++i) U32(ctx + 8u * i) = gpr[i];
    gpr[1] = 0x801E4B00u;
    U32(ctx + 0x360u) = mfcr();  U32(ctx + 0x368u) = mfmsr();
    reinterpret_cast<void (*)(uint32_t)>(0x8007E290u)(ctx);          // special registers
    reinterpret_cast<void (*)(uint32_t)>(0x8007E0D0u)(ctx);          // FP state
    const uint32_t msr = mfmsr();  mtmsr(msr ^ 0x10u); sync();        // MSR[RI] off while reading the frame
    const uint32_t r31_saved = U32(0x80000DF8u), lr_saved = U32(0x80000DECu), srr0 = U32(0x80000DF4u), srr1 = U32(0x80000DF0u);
    const uint32_t vector = U32(0x80000DE8u) >> 8;
    mtmsr(msr); sync();
    gpr[2] = 0x802713A0u; gpr[13] = 0x802613A0u;                      // small-data bases
    U32(ctx + 0xF8u) = r31_saved;  U32(ctx + 0x358u) = lr_saved;  U32(ctx + 0x370u) = srr0;
    U32(ctx + 0x378u) = srr1 & ~0x600u;  U32(ctx + 0x580u) = vector;
    // debug interrupt status: save and mask the EXI/DI (0xCC004010) halfword
    U32(ctx + 0x6C8u) = U16(0xCC004010u);  U16(0xCC004010u) = 0xFFu;
    mtspr(0x3F5, 0);

    if (vector == 0xD) {                                              // trace / single-step exception
        if (U32(ctx + 0x6F0u) != 0) {                                 // pending step: re-issue
            U32(ctx + 0x6F0u) = 0;  U32(ctx + 0x450u) = U32(ctx + 0x6F4u);
            reinterpret_cast<void (*)(void)>(0x8007DCB4u)();  return;
        }
        if (U32(ctx + 0x6C0u) != 0) {                                 // clear the breakpoint-in-use mask at ctx+0x6C4 offset
            const uint32_t slot = ctx + U32(ctx + 0x6C4u);
            U32(slot) = U32(slot) & ~0x600u;  U32(ctx + 0x6C0u) = 0;
        }
    } else {
        reinterpret_cast<void (*)(void)>(0x80080620u)();
        const uint32_t v = U32(ctx + 0x580u);
        if (v == 7) {                                                 // program exception: read the trap word at SRR0
            const uint32_t pc = U32(ctx + 0x370u);
            const int32_t word = S32(pc);
            if (word > 0x5F || word < 0x50) {
                if (word == 1) {                                      // 'trap #1': report and advance
                    U32(ctx + 0x580u) = 0x1E;  U32(ctx + 0x370u) = pc + 4;
                    (U32(ctx + 0x6D0u) == 0 ? reinterpret_cast<void (*)(const char *)>(0x8008A9B4u)
                                            : reinterpret_cast<void (*)(const char *)>(0x8007DE68u))(reinterpret_cast<const char *>(0x80183B65u));
                } else if (word == 4) { reinterpret_cast<void (*)(void)>(0x8007DE3Cu)(); return; }
                else if (word == 3)   { reinterpret_cast<void (*)(void)>(0x8007DD8Cu)(); return; }
                else if (word == 2) {
                    U32(ctx + 0x370u) = pc + 4;
                    if (reinterpret_cast<int32_t (*)(void)>(U32(ctx + 0x69Cu))() == 0) { reinterpret_cast<void (*)(void)>(0x8007DCB4u)(); return; }
                    U32(ctx + 0x6BCu) = 1;  goto finish;
                } else if (word >= 0x10) {
                    if (word > 0x16 && !(U32(ctx + 0x6CCu) == 4 && word <= 0x1B)) { /* fall to clear */ }
                    else { reinterpret_cast<void (*)(uint32_t)>(0x8007F190u)(static_cast<uint32_t>(word) & 0xFu); return; }
                }
            }
        } else if (v == 3) {                                          // DSI: check DSISR bit 22 then try the data-access fix-up
            if (((U32(ctx + 0x440u) << 10) >> 31) != 0) {
                if (reinterpret_cast<int32_t (*)(void)>(0x8007EDF0u)() != 0) {
                    U32(ctx + 0x378u) |= 0x400u;  U32(ctx + 0x6F4u) = U32(ctx + 0x450u);
                    U32(ctx + 0x450u) = 0;  U32(ctx + 0x6F0u) = 1;
                    reinterpret_cast<void (*)(void)>(0x8007DCB4u)();  return;
                }
                U32(ctx + 0x580u) = 0x1F;
            }
        }
        U32(ctx + 0x6BCu) = 0;
    }
finish:
    U32(0x80183A30u) = 1;
    if (U32(ctx + 0x6BCu) != 0) { reinterpret_cast<void (*)(void)>(0x8007D560u)(); return; }
    reinterpret_cast<void (*)(const char *, uint32_t)>(U32(ctx + 0x6A4u))(reinterpret_cast<const char *>(0x80183B10u), 8u);   // transmit "stopped" packet
    reinterpret_cast<void (*)(void)>(0x8007D560u)();
}
}
