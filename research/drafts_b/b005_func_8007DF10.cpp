// UNVERIFIED draft. func_8007DF10 (0x8007DF10..0x8007E0D0): restores the floating point part of a saved CPU context
// (a fragment entered with r31 = context pointer, ie. a continuation of the register-restore code; it ends with a blr at 0x8007E0CC).
#include "H_common.h"
extern "C" {

// Context layout read here (offsets from ctx):
//   +0x100 + 8*i : f0..f31 (doubles)      +0x200 : FPSCR image (a double whose low word is FPSCR)
//   +0x208 + 8*i : GQR0..GQR7 (SPR 0x390..0x397)      +0x248 + 8*i : paired-single halves ps0..ps31 (psq_l f_i, ...)
void func_8007DF10(uint32_t ctx /* r31 */) {
    // Enable the FPU: MSR = (MSR & ~0x900) | 0x2000 (clear FE0/FE1, set FP), then load the saved FPSCR.
    mtmsr((mfmsr() & ~0x900u) | 0x2000u);
    isync();
    mtfsf_all(*reinterpret_cast<volatile double *>(ctx + 0x200u));

    // HID2 (SPR 0x398) bit 29 (PSE: paired-single enable): when set, restore GQR0..7 and the paired-single halves.
    if (((mfspr(0x398) >> 29) & 1u) != 0u) {
        mtspr(0x390, 0);                      // GQR0 := 0 so that the psq_l below load plain floats
        isync();
        for (unsigned i = 0; i < 32; ++i)     // 32 paired loads with displacement 0x248 + 8*i
            psq_l(i, ctx + 0x248u + 8u * i, /*w=*/0, /*gqr=*/0);   // psq_l frD,d(r31),0,0
        for (unsigned i = 0; i < 8; ++i)
            mtspr(0x390 + i, U32(ctx + 0x208u + 8u * i));
    }

    for (unsigned i = 0; i < 32; ++i)
        fpr[i] = *reinterpret_cast<volatile double *>(ctx + 0x100u + 8u * i);

    // Switch FPU ownership: low-memory OS globals hold the current FP-owner contexts (0x800000D4 current, 0x800000D8 previous).
    const uint32_t current  = U32(0x800000D4u);
    const uint32_t previous = U32(0x800000D8u);
    if (current != previous) {
        reinterpret_cast<void (*)(void)>(0x8007EC8Cu)();                    // save/flush step for the outgoing owner
        if (previous != 0u) {
            const uint16_t saved = U16(previous + 0x1A2u);
            U16(previous + 0x1A2u) = saved | 1u;                           // mark the context "FP state live"
            const uint32_t ret = reinterpret_cast<uint32_t (*)(uint32_t)>(0x8007EB64u)(previous);
            U16(ret + 0x1A2u) = saved;                                     // restore the original flag halfword on the returned context
        }
    }
}
}
