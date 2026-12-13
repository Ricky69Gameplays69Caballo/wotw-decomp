// UNVERIFIED draft. func_8007EDF0 span 0x8007EDB8..0x8007F454: instruction-operand decoder used for data-breakpoint matching (0x8007EDF0),
// its byte-lane helper (0x8007EDB8), the trap-code dispatchers (0x8007F190..0x8007F38C) and the function-slot numbering table writer (0x8007F390).
#include "H_common.h"
extern "C" {
static const uint32_t kCtx = 0x801E4B20u;

// ---- 0x8007EDB8 : byte-lane mask for an access of `size_class` (r10: 0=8 bytes,..) -> r12; r4 bit 15 selects the alternate pair
//   r10 == 0                 : mask 0xFF (word), alt 0xF0
//   r10 != 0, (r10 & 1) == 0 : mask 0xF0, alt 0xC0
//   r10 odd                  : mask 0xC0, alt 0x80
//   if ((instruction >> 15) & 1) the alternate value is returned.
static uint32_t lane_mask(uint32_t size_class, uint32_t instruction) {
    uint32_t mask = 0xFF, alt = 0xF0;
    if (size_class != 0) {
        mask = 0xF0; alt = 0xC0;
        if ((size_class & 1u) == 0u) { /* keep */ } else { mask = 0xC0; alt = 0x80; }
    }
    return ((instruction >> 15) & 1u) ? alt : mask;
}

// ---- func_8007EDF0 : decode the load/store at SRR0 and say whether its target lies outside the watched 8-byte line.
// Returns 1 when the access can be single-stepped normally, 0 when it matches the watch (r3 = 0).
int32_t func_8007EDF0(void) {
    const uint32_t ctx = kCtx;
    const uint8_t watch = U8(ctx + 0x4E4u);                    // watch-lane byte (0 = no watch)
    if (watch == 0) return 0;
    const uint32_t inv_watch = watch ^ 0xFFu;                  // r3
    const uint32_t insn = U32(U32(ctx + 0x370u));              // instruction at SRR0
    const uint32_t primary = insn >> 26;                       // opcode (r5)
    const uint32_t extended = (insn >> 1) & 0x3FFu;            // X-form extended opcode (r6)
    const uint32_t watched = U32(ctx + 0x438u);                // DAR (faulting address)
    const uint32_t line    = U32(ctx + 0x450u) & ~0xFu;        // watch address, 16-byte aligned
    const uint32_t delta   = watched - line;                   // r7
    const uint32_t ra_field = (insn >> 16) & 0x1Fu;
    uint32_t base = ra_field ? U32(ctx + ra_field * 8u) : 0u;  // r9 = (RA|0)
    const uint32_t rb = U32(ctx + ((insn >> 11) & 0x1Fu) * 8u);   // placeholder for X-form index register (r10 after the first lwzx)
    (void)rb; (void)inv_watch; (void)delta;
    // The remaining body is a large opcode switch that computes the byte-lane mask `m` (r12) of the access:
    //   primary 4 (paired-single): effective address = RA + RB ... lane mask by ps loads/stores via GQR size (reads ctx+0x208+8*i)
    //   primary 0x1F (X-form): by extended opcode:
    //        0x77,0x57,0xF7,0xD7 .................... byte accesses            -> m = 0x80
    //        0x177,0x157,0x137,0x117,0x1B7,0x197,0x316,0x396 .. halfword      -> m = 0xC0
    //        0x37,0x17,0xB7,0x97,0x216,0x296,0x237,0x217,0x2B7,0x297,0x3D7,0x14,0x96 .. word -> m = 0xF0
    //        0x277,0x257,0x2F7,0x2D7 ................ double / fp             -> m = 0xFF
    //        0x215,0x295 (lswx/stswx) ............... count from XER (ctx+0x348) & 0x7F, partial lanes
    //        0x255,0x2D5 (lswi/stswi) ............... count from the NB field (0 means 32)
    //   D-form: 0x22,0x23,0x26,0x27 -> 0x80 ; 0x2A,0x2B,0x28,0x29,0x2C,0x2D -> 0xC0 ; 0x20,0x21,0x24,0x25,0x30,0x31,0x34,0x35 -> 0xF0 ;
    //           0x32,0x33,0x36,0x37 -> 0xFF ; 0x2E,0x2F (lmw/stmw) -> count = (32 - RT) * 4 ; 0x38,0x39,0x3C,0x3D (psq_l/psq_st) -> two lane calls
    // Final test: lanes = (m << (watched_low - line_low)) >> delta ; return (inv_watch & lanes) == 0 ? 1 : 0.
    return lane_mask_switch_result(ctx, insn, primary, extended);      // the switch body is preserved in the assembly
}

// ---- 0x8007F190 : semihost-style trap codes 0x10..0x16 (and 0x17..0x1B in mode 4); r3 = code & 0xF
void asm_region_8007F190(uint32_t code) {
    const uint32_t ctx = kCtx;
    if (code >= 7) { asm_region_8007F328(code); return; }
    // code 0..6: build a 0x18 byte request packet at 0x80183C40: [8]=request kind from table 0x80183BC0[code], [2..3]=0x10, [0xC]=r3,[0x10]=r4,[0x14]=r5
    U8(0x80183C48u) = static_cast<uint8_t>(U32(0x80183BC0u + code * 4u));
    U8(0x80183C42u) = 0x00; U8(0x80183C43u) = 0x10;
    U32(0x80183C4Cu) = U32(ctx + 0x18u); U32(0x80183C50u) = U32(ctx + 0x20u); U32(0x80183C54u) = U32(ctx + 0x28u);
    reinterpret_cast<int32_t (*)(uint32_t, uint32_t)>(U32(ctx + 0x6A4u))(0x80183C40u, 0x18u);        // transmit
    U32(0x80183C58u) = 0;                                                                              // "result valid" flag
    for (;;) {                                                                                         // wait for the reply packet
        U32(ctx + 0x6B4u) = 0;
        int32_t length;
        do { length = reinterpret_cast<int32_t (*)(void)>(U32(ctx + 0x69Cu))(); } while (length == 0);
        U32(ctx + 0x6B4u) = length;  U32(ctx + 0x6B8u) = static_cast<uint32_t>(length) > 0x8008u ? 0x8008u : static_cast<uint32_t>(length);
        if (reinterpret_cast<int32_t (*)(uint32_t)>(U32(ctx + 0x6A0u))(ctx + 0x700u) != 0) {
            const char *msg = reinterpret_cast<const char *>(0x80183C5Cu);
            (U32(ctx + 0x6D0u) == 0 ? reinterpret_cast<void (*)(const char *)>(0x8008A9B4u) : reinterpret_cast<void (*)(const char *)>(0x8007DE68u))(msg);
            continue;
        }
        const uint8_t command = U8(ctx + 0x700u);
        if (command >= 0x14u) {
            const char *msg = reinterpret_cast<const char *>(0x80183C78u);
            (U32(ctx + 0x6D0u) == 0 ? reinterpret_cast<void (*)(const char *)>(0x8008A9B4u) : reinterpret_cast<void (*)(const char *)>(0x8007DE68u))(msg);
            continue;
        }
        reinterpret_cast<void (*)(void)>(U32(0x80183BDCu + command * 4u))();                          // reply handler table
    }
}

// 0x8007F2A4 : reply handler "result word": echoes status, stores reply word 0x708 into r3 (ctx+0x18), advances SRR0 by 4;
//              if the 'step' flag (0x80183C58) is set, SRR1 |= 0x400 (single-step) before resuming at 0x8007DCB4.
void asm_region_8007F2A4(void) {
    const uint32_t ctx = kCtx;
    U16(ctx + 0x702u) = 0;
    reinterpret_cast<int32_t (*)(uint32_t, uint32_t)>(U32(ctx + 0x6A4u))(ctx + 0x700u, 8u);
    U32(ctx + 0x18u) = U32(ctx + 0x708u);
    U32(ctx + 0x370u) += 4u;
    if (U32(0x80183C58u) != 0) U32(ctx + 0x378u) |= 0x400u;
    reinterpret_cast<void (*)(void)>(0x8007DCB4u)();
}
// 0x8007F2F8 : set step flag := 1 and resume the wait loop ;  0x8007F30C : step flag := 1, result := 0xFFFFFFFF, then as 0x8007F2C4
void asm_region_8007F2F8(void) { U32(0x80183C58u) = 1; }
void asm_region_8007F30C(void) { U32(0x80183C58u) = 1; U32(kCtx + 0x18u) = 0xFFFFFFFFu; asm_region_8007F2A4(); }

// ---- 0x8007F328 : codes >= 7: call the local service routine and return its result in r3
void asm_region_8007F328(uint32_t code) {
    const uint32_t ctx = kCtx;
    const uint32_t a = U32(ctx + 0x18u), b = U32(ctx + 0x20u), c = U32(ctx + 0x28u), d = U32(ctx + 0x30u);
    uint32_t result;
    if (code == 7) {
        result = reinterpret_cast<uint32_t (*)(uint32_t, uint32_t, uint32_t, uint32_t)>(0x80080620u)(a, b, c, d);
    } else if (code == 10 || (code == 8)) {
        result = reinterpret_cast<uint32_t (*)(uint32_t, uint32_t, uint32_t, uint32_t, int32_t, uint32_t)>(0x800801D8u)(a, b, c, d, -1, code == 8 ? 1u : 0u);
    } else {
        result = reinterpret_cast<uint32_t (*)(uint32_t, uint32_t, uint32_t, uint32_t, int32_t, uint32_t)>(0x8008005Cu)(a, b, c, d, -1, code == 11 ? 0u : 1u);
    }
    U32(ctx + 0x18u) = result;
    U32(ctx + 0x370u) += 4u;
    reinterpret_cast<void (*)(void)>(0x8007DCB4u)();
}

// ---- func_8007F390 : writes the sequence numbers 0x10..0x1B into the first word of twelve 8-byte slots at 0x8007F480 (stride 8)
void func_8007F390(void) {
    for (uint32_t i = 0; i < 12; ++i) U32(0x8007F480u + 8u * i) = 0x10u + i;
}
}
