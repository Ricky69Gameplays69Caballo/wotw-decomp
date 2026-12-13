// UNVERIFIED draft. func_8007E0D0 (0x8007E0D0..0x8007E290) and func_8007E290 (0x8007E290..0x8007E4A0, plus the trampoline words to 0x8007E4DC).
// Both save CPU state into a context image at r31 (the debug link context 0x801E4B20): FP/paired-single state, then special registers.
#include "H_common.h"
extern "C" {

// ---- func_8007E0D0 : save FPRs / GQRs / FPSCR
void func_8007E0D0(uint32_t ctx /* r31 */) {
    mtmsr((mfmsr() & ~0x900u) | 0x2000u);                 // FP enable, clear FE0/FE1
    isync();
    const uint32_t current  = U32(0x800000D4u);
    const uint32_t previous = U32(0x800000D8u);
    if (previous != current) {                            // OS FPU-owner bookkeeping (same helpers as the restore path)
        if (previous != 0u) reinterpret_cast<void (*)(void)>(0x8007EC8Cu)();
        const uint16_t saved = U16(current + 0x1A2u);
        U16(current + 0x1A2u) = saved | 1u;
        const uint32_t ret = reinterpret_cast<uint32_t (*)(uint32_t)>(0x8007EB64u)(current);
        U16(ret + 0x1A2u) = saved;
    }
    for (unsigned i = 0; i < 32; ++i)                     // stfd f_i, 0x100 + 8*i
        *reinterpret_cast<volatile double *>(ctx + 0x100u + 8u * i) = fpr[i];
    if (((mfspr(0x398) >> 29) & 1u) != 0u) {              // HID2[PSE]
        for (unsigned i = 0; i < 8; ++i) U32(ctx + 0x208u + 8u * i) = mfspr(0x390 + i);   // GQR0..GQR7
        mtspr(0x390, 0); isync();
        for (unsigned i = 0; i < 32; ++i) psq_st(i, ctx + 0x248u + 8u * i, /*w=*/0, /*gqr=*/0);  // paired halves
    }
    *reinterpret_cast<volatile double *>(ctx + 0x200u) = mffs();   // FPSCR image
}

// ---- func_8007E290 : save special registers (offsets from ctx = r31)
void func_8007E290(uint32_t ctx /* r31 */) {
    U32(ctx + 0x348u) = mfxer();   U32(ctx + 0x350u) = mfctr();
    U32(ctx + 0x380u) = mfspr(0x3F0);  U32(ctx + 0x388u) = mfspr(0x3F1);          // DMAU / DMAL? (SPR 1008/1009 = HID0/HID1)
    for (unsigned i = 0; i < 4; ++i) {                                           // instruction BATs, upper at 0x398+16*i, lower at 0x3A0+16*i
        U32(ctx + 0x398u + 16u * i) = mfibatu(i);  U32(ctx + 0x3A0u + 16u * i) = mfibatl(i);
    }
    for (unsigned i = 0; i < 4; ++i) {                                           // data BATs from 0x3D8
        U32(ctx + 0x3D8u + 16u * i) = mfdbatu(i);  U32(ctx + 0x3E0u + 16u * i) = mfdbatl(i);
    }
    for (unsigned i = 0; i < 16; ++i) U32(ctx + 0x500u + 8u * i) = mfsr(i);      // segment registers
    static const struct { uint16_t spr; uint16_t off; } kSprs[] = {
        {0x110,0x418},{0x111,0x420},{0x112,0x428},{0x113,0x430},   // SPRG0..3
        {0x013,0x438},{0x012,0x440},                                // DAR, DSISR  (mfdar / mfdsisr)
        {0x11A,0x448},{0x3F5,0x450},{0x11C,0x458},{0x11D,0x460},   // EAR? / HID? / TBL / TBU
        {0x3F9,0x468},{0x016,0x470},{0x3F2,0x478},                  // L2CR, DEC, HID2-adjacent
        {0x3B9,0x480},{0x3BA,0x488},{0x3BD,0x490},{0x3BE,0x498},   // UPMC1 / UPMC2 / UPMC3? performance counters
        {0x3BB,0x4A0},{0x3B8,0x4A8},{0x3BC,0x4B0},
        {0x3FC,0x4B8},{0x3FD,0x4C0},{0x3FE,0x4C8},                  // WPAR / DMA_U / DMA_L
        {0x019,0x4D8},                                              // SDR1
        {0x39B,0x4F0},{0x39A,0x4E8},{0x399,0x4F8},{0x398,0x390},   // HID registers, incl. HID2 at +0x390
    };
    for (unsigned i = 0; i < sizeof(kSprs) / sizeof(kSprs[0]); ++i)
        U32(ctx + kSprs[i].off) = mfspr(kSprs[i].spr);
    U32(ctx + 0x4D0u) = mficcr();  U32(ctx + 0x4E0u) = mfpvr();
}

// ---- trampoline words at 0x8007E4A4..0x8007E4E4 : first-level handler that saves r31 / SRR0 / SRR1 into low memory
//   (0x80000DF8 r31, 0x80000DF4 SRR0, 0x80000DF0 SRR1, 0x80000DEC LR, 0x80000DE8 LR-of-exception-vector), loads SRR0 := 0x8007E5A8,
//   SRR1 := MSR | 0x30 (IR|DR on) and returns with rfi into func_8007E58C's handler body.
void asm_region_8007E4A4(void) {
    U32(0x80000DF8u) = r31;  U32(0x80000DF4u) = mfspr(0x1A) /*SRR0*/;  U32(0x80000DF0u) = mfspr(0x1B) /*SRR1*/;
    mtspr(0x1B, mfmsr() | 0x30u);                        // SRR1 := MSR | IR | DR
    mtspr(0x1A, 0x8007E5A8u);                            // SRR0 := entry of the saving handler
    U32(0x80000DECu) = mflr();                           // bl to the next instruction gives LR = fall-through
    U32(0x80000DE8u) = mflr();
    rfi();
}
}
