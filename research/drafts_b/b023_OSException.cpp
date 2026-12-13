// UNVERIFIED draft. OSExceptionInit (0x80088B60, 640 B), OSExceptionVector (0x80088E38, 156 B), OSDefaultExceptionHandler (0x80088ED4, 88 B).
#include "H_common.h"
extern "C" {

// The exception stub __OSExceptionVector (0x8008FE38 region, 0x80088E38 in this build) is copied to each of the low-memory vectors
// 0x80000100 + 0x100*n  (n = 0..14).  The vector stub: saves r3-r5 etc. into the current context (OSContext pointer at 0x800000C0),
// marks it as an exception context (flags |= 2), then dispatches through the handler table at 0x80003000 + 4*exception number.
void OSExceptionInit(void) {
    const uint32_t saved_stub_word = U32(0x80090000u - 0x7160u);                   // r25 : word saved from the table at 0x80088FA0 and restored at the end
    const uint32_t vector_template     = 0x80090000u - 0x71C8u;                    // r24 : __OSExceptionVector start  (0x80088E38)
    const uint32_t vector_template_end = 0x80090000u - 0x7130u;                    // end of the stub (0x80088ED0)
    const uint32_t vector_size = vector_template_end - vector_template;            // r23 : 0x98
    const uint32_t vector_in_low_mem = 0x80000060u;                                 // r20 : slot checked first
    const uint32_t messages = 0x801843A8u;                                          // r29 : message table

    // debug-mode thunk at 0x80000060 (only installed when nothing else owns it)
    if (U32(0x80000060u) == 0) {
        reinterpret_cast<void (*)(const char *)>(0x800928ACu)(reinterpret_cast<const char *>(messages + 0x160));           // DBPrintf("Installing OSDBIntegrator\n")
        const uint32_t size = (0x80090000u - 0x71FCu) - (0x80090000u - 0x7220u);   // length of the integrator stub
        reinterpret_cast<void (*)(uint32_t, uint32_t, uint32_t)>(0x800827D0u)(vector_in_low_mem, 0x80090000u - 0x7220u, size);   // memcpy
        reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x80089D80u)(vector_in_low_mem, size);                             // DCFlushRangeNoSync
        reinterpret_cast<void (*)(void)>(0)();                                                                              // sync (barrier)
        reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x80089DD8u)(vector_in_low_mem, size);                             // ICInvalidateRange
    }

    const uint32_t nop_tail_template = 0x80090000u - 0x71FCu;                       // r31
    const uint32_t nop_tail_size = (0x80090000u - 0x71F8u) - nop_tail_template;     // r27 = 4
    for (uint8_t exception = 0; exception < 15; ++exception) {
        const uint32_t slot = U32(0x801843A8u + 0x124u + 4u * exception);           // r28 : vector address table
        if (SDATA_dbg_ptr() != 0 && U32(SDATA_dbg_ptr()) >= 2 && reinterpret_cast<int32_t (*)(uint32_t)>(0x80092890u)(exception) != 0) {
            reinterpret_cast<void (*)(const char *, uint32_t)>(0x800928ACu)(reinterpret_cast<const char *>(messages + 0x17C), exception);   // "Skipping exception %d (debugger owns it)\n"
            continue;
        }
        U32(0x80090000u - 0x7160u) = saved_stub_word | exception;                    // patch the stub's exception number into the template
        uint32_t dst;
        if (reinterpret_cast<int32_t (*)(uint32_t)>(0x80092890u)(exception) != 0) {
            reinterpret_cast<void (*)(const char *, uint32_t)>(0x800928ACu)(reinterpret_cast<const char *>(messages + 0x1AC), exception);   // "Exception %d: integrator thunk\n"
            reinterpret_cast<void (*)(uint32_t, uint32_t, uint32_t)>(0x800827D0u)(0x80090000u - 0x7170u, nop_tail_template, nop_tail_size);
        } else {
            dst = 0x80090000u - 0x7170u;
            for (uint32_t i = 0; i < ((nop_tail_size + 3u) >> 2); ++i) U32(dst + 4u * i) = 0x60000000u;                                 // fill with `nop`
        }
        const uint32_t vector_address = slot + 0x80000000u;                          // addis r20, r3, -0x8000 : uncached to cached
        reinterpret_cast<void (*)(uint32_t, uint32_t, uint32_t)>(0x800827D0u)(vector_address, vector_template, vector_size);   // copy stub
        reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x80089D80u)(vector_address, vector_size);
        reinterpret_cast<void (*)(void)>(0)();                                       // sync
        reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x80089DD8u)(vector_address, vector_size);
    }
    U32(0x802613A0u - 0x79DCu) = 0x80003000u;                                         // handler table base (r13-0x79DC)
    for (uint8_t exception = 0; exception < 15; ++exception)
        reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x80088E08u)(exception, 0x80090000u - 0x712Cu);   // __OSSetExceptionHandler(n, OSDefaultExceptionHandler)
    U32(0x80090000u - 0x7160u) = saved_stub_word;
    reinterpret_cast<void (*)(const char *)>(0x800928ACu)(reinterpret_cast<const char *>(messages + 0x1DC));                          // "Exceptions initialized...\n"
}

// ---- OSExceptionVector (0x80088E38): the stub copied into every vector.  r3 = exception number (patched in), r4 = scratch.
//   mtspr SPRG0, r4 ; r4 = *(0x800000C0) (current context) ; ctx->gpr[3] = r3 ; ctx->gpr[4] = SPRG0 ; ctx->gpr[5] = r5 ;
//   ctx->state |= 2 ; save CR, LR, CTR, XER, SRR0, SRR1 into the context ; MSR |= 0x30 ; r4 = *(0x800000D4) (physical context)
//   if (!(SRR1 & 2)) -> SRR0 := OSDefaultExceptionHandler's entry stub (0x80088ED4-0x...)  else SRR0 := handlerTable[r3 * 4 + 0x3000]  ; rfi
void OSExceptionVector(void) {
    OSContext *ctx = reinterpret_cast<OSContext *>(U32(0x800000C0u));
    ctx->gpr[3] = r3; ctx->gpr[4] = sprg0; ctx->gpr[5] = r5;
    ctx->state |= 2;
    ctx->cr = mfcr(); ctx->lr = mflr(); ctx->ctr = mfctr(); ctx->xer = mfxer(); ctx->srr0 = mfspr(0x1A); ctx->srr1 = mfspr(0x1B);
    mtspr(0x1B, mfmsr() | 0x30u);                                                      // translation back on
    if ((ctx->srr1 & 2u) == 0u) mtspr(0x1A, 0x80090000u - 0x712Cu);                    // RI clear: go to the default handler
    else                        mtspr(0x1A, U32(0x80003000u + (exception_number << 2)));
    rfi();
}

// ---- OSDefaultExceptionHandler (0x80088ED4): saves the registers not yet saved (r0-r2, r6-r31, GQR1..7, DSISR, DAR) then
// branches into the generic dump routine at 0x8008AD78 (OSLoadContext/OSReport path).
void OSDefaultExceptionHandler(uint32_t exception, OSContext *ctx) {
    ctx->gpr[0] = r0; ctx->gpr[1] = r1; ctx->gpr[2] = r2;
    for (unsigned i = 6; i < 32; ++i) ctx->gpr[i] = gpr_value(i);
    for (unsigned q = 1; q <= 7; ++q) ctx->gqr[q] = mfspr(0x390 + q);                  // stored at +0x1A8 + 4*(q-1)
    const uint32_t dsisr = mfdsisr(), dar = mfdar();
    reinterpret_cast<void (*)(uint32_t, OSContext *, uint32_t, uint32_t)>(0x8008AD78u)(exception, ctx, dsisr, dar);   // __OSUnhandledException
}
}
