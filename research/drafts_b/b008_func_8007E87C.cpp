// UNVERIFIED draft. func_8007E87C span 0x8007E87C..0x8007EB64 (exception-vector installer plus register-save trampolines)
// and func_8007EC8C (0x8007EC8C..0x8007EDB8, save of an OSContext's FPU state).
#include "H_common.h"
extern "C" {
static const uint32_t kCtx = 0x801E4B20u;

// ---- 0x8007E87C : install the debug exception stubs in low memory.
//   `mask`  (r3) : bit0 = hook vectors via the per-vector table, bit1 = (not used here), bit2 = hook the 0x80000300 DSI vector with a branch
//   `value` (r4) : stored at 0x80000044 (second word of the debug info block); 0x80000040 := 1.
void func_8007E87C(uint32_t mask, uint32_t value) {
    U32(0x80000044u) = value;
    U32(0x80000040u) = 1;
    if (mask & 4u) {                                       // DSI vector 0x80000300: nop (0x60000000) then `b 0x8007EA28`
        U32(0x80000300u) = 0x60000000u;
        U32(0x80000304u) = 0x48000000u | ((0x8007EA28u - 0x80000304u) & 0x03FFFFFFu);
        mask &= ~2u;
    }
    // Copy the 0x54-byte vector stub at 0x8007E4A0 (21 words) into every enabled exception vector 0x80000100 + 0x100*bit
    uint32_t vector = 0x80000100u;
    for (uint32_t bit = 1u; bit != 0u && (bit << 0) <= 0x80000000u; bit <<= 1, vector += 0x100u) {
        if ((mask & bit) == 0u) continue;
        const uint32_t *src = reinterpret_cast<const uint32_t *>(0x8007E4A0u);
        volatile uint32_t *dst = reinterpret_cast<volatile uint32_t *>(vector);
        for (unsigned i = 0; i < 21u; ++i) dst[i] = src[1 + i];
    }
    // Copy the 0xB0-byte trampoline (44 words) from 0x8007E4F4 to 0x800006FC.
    for (unsigned i = 0; i < 44u; ++i) U32(0x80000700u + 4u * i) = U32(0x8007E4F8u + 4u * i);
    // Copy the 0x104-byte block (65 words) at 0x80000500 to 0x801ED228 (the saved original handler).
    for (unsigned i = 0; i < 65u; ++i) U32(0x801ED228u + 4u * i) = U32(0x80000500u + 4u * i);
    // Find the word 0x38600004 (li r3,4) in that copy; patch the following word to `li r3,6` (0x38600006).
    uint32_t cursor = 0x801ED228u;
    const uint32_t end = 0x801ED228u + 0x104u;
    bool found = false;
    do {
        cursor += 4u;
        if (U32(cursor) == 0x38600004u) { found = true; break; }
    } while (cursor < end);
    if (!found) {
        const char *message = reinterpret_cast<const char *>(0x80183B7Cu);
        if (U32(kCtx + 0x6D0u) == 0) reinterpret_cast<void (*)(const char *)>(0x8008A9B4u)(message);
        else                         reinterpret_cast<void (*)(const char *)>(0x8007DE68u)(message);
        reinterpret_cast<void (*)(void)>(0x80088400u)();      // tail-branches (does not return here)
        return;
    }
    U32(cursor) = 0x38600006u;
    // Relocate the branch offset stored at 0x8000075C by the distance to 0x8007E4F8
    U32(0x8000075Cu) = U32(0x8000075Cu) + (0x8007E4F8u - 0x80000700u);
    reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x80089D20u)(0x80000100u, 0x2000u);   // DCFlushRange
    reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x80089DD8u)(0x80000100u, 0x2000u);   // ICInvalidateRange
    reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x80089DD8u)(0u, 0x2000u);
}

// ---- 0x8007EA10..0x8007EB50 : vector trampolines that stage r31 and jump into the register saver at 0x8007E67C
// 0x8007EA10  SPRG1 := r31 ; SPRG2 := 4 ; r31 := kCtx ; continue at 0x8007EA9C
// 0x8007EA28  SPRG1 := r31 ; SPRG0 := SRR0 ; SRR0 := 0x8007EA44 ; rfi
// 0x8007EA44  SPRG3 := CR ; if (ctx[0x6EC] != 0) { CR := SPRG3 ; SRR0 := 0x8007D198 ; r31 := SPRG1 ; rfi }
//             else { CR := SPRG3 ; SRR0 := SPRG0 ; SPRG2 := 3 ; r31 := kCtx }
// 0x8007EA9C  stores r0..r30 into ctx (stride 8), r1 := 0x801E4B00, saves LR in r28, CR at +0x360, MSR at +0x368,
//             calls 0x8007E290 and 0x8007E0D0, then jumps to 0x8007E67C with r4=SPRG1 r5=LR r6=SRR0 r7=SRR1 r8=SPRG2.
void asm_region_8007EA10(void) {
    mtspr(0x111, r31); mtspr(0x112, 4); r31 = kCtx;
    save_registers_and_enter(kCtx);
}
// 0x8007EB54 (tail): returns the logging-sink flag ctx[0x6D0]
uint32_t asm_region_8007EB54(void) { return U32(kCtx + 0x6D0u); }

// ---- func_8007EC8C : save FP state of the OSContext in r3 and mark it "FPU saved"
void func_8007EC8C(uint32_t context /* r3 -> r5 */) {
    U16(context + 0x1A2u) |= 1u;
    for (unsigned i = 0; i < 32; ++i) *reinterpret_cast<volatile double *>(context + 0x90u + 8u * i) = fpr[i];   // stfd f_i
    *reinterpret_cast<volatile double *>(context + 0x190u) = mffs();                                              // FPSCR
    fpr[0] = *reinterpret_cast<volatile double *>(context + 0x90u);                                               // restore f0
    if (((mfspr(0x398) >> 29) & 1u) != 0u)                                                                        // HID2[PSE]: paired-single halves
        for (unsigned i = 0; i < 32; ++i) psq_st(i, context + 0x1C8u + 8u * i, /*w=*/0, /*gqr=*/0);               // psq_st frS,d(r5),0,0 (word forms 0xF0..)
}
}
