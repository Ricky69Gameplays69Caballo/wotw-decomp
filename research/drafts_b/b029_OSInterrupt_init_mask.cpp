// UNVERIFIED draft. __OSInterruptInit (func_8008B0DC, 116 B) and SetInterruptMask (func_8008B150, 728 B).
#include "H_common.h"
extern "C" {

// ---- __OSInterruptInit: points the interrupt handler table (r13-0x79A0) at 0x80003040 and clears its 128 bytes, clears the prev/current
// interrupt-mask words at 0x800000C4 / 0x800000C8, programs the processor-interface interrupt mask (0xCC003004 := 0xF0, unmask nothing)
// and installs ExternalInterruptHandler (0x8008B87C-ish at 0x80090000-0x4784) for exception 4 (external interrupt).
void __OSInterruptInit(void) {
    U32(0x802613A0u - 0x79A0u) = 0x80003040u;                                           // InterruptHandlerTable
    reinterpret_cast<void *(*)(void *, int, uint32_t)>(0x80082874u)(reinterpret_cast<void *>(0x80003040u), 0, 0x80);   // memset
    U32(0x800000C4u) = 0;                                                               // PrevIntMask
    U32(0x800000C8u) = 0;                                                               // CurrIntMask
    U32(0xCC003004u) = 0xF0;                                                            // PI interrupt mask: only the reset/memory-error bits
    reinterpret_cast<uint32_t (*)(uint32_t)>(0x8008B428u)(0xFFFFFFE0u);                  // __OSMaskInterrupts(everything except the 5 low bits)
    reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x80088E08u)(4u, 0x80090000u - 0x4784u);   // __OSSetExceptionHandler(4 = external interrupt)
}

// ---- SetInterruptMask(mask = r3, current = r4) : translates the OS interrupt-mask bits (bit 0 = most significant, ordered by cntlzw of `mask`)
// into the hardware masks of the owning block and returns `mask` with the handled group cleared.
//   groups: 0..4 (mem 0x4000: MEM 0..4 -> 0xCC00401C halfword, one bit per source, 0 = unmasked)
//           5..7 (DSP 0x5000+0xA: AI/ARAM/DSP interrupt enables 0x10/0x40/0x100)
//           8 (0xCC006C00 AI: bit 4)           9..11 (0xCC006800 EXI ch0: enables 1/4/0x400 -> masks 0x2C10)
//           12..14 (EXI ch1 0xCC006814: 1/4/0x400)         15..16 (EXI ch2 0xCC006828: 1/4)
//           17..26 (PI 0xCC003004 and bits for the remaining sources, ORed starting from 0xF0)
uint32_t SetInterruptMask(uint32_t mask, uint32_t current) {
    const unsigned group = clz32(mask);                         // index of the highest pending group bit
    auto bit = [&](unsigned b) { return (current >> (31 - b)) & 1u; };           // bit b counted from the MSB (rlwinm mask)
    if (group >= 0x1B) return mask;
    if (group <= 4) {                                           // MEM interrupt sources 0..4
        uint32_t m = 0;
        if (!bit(0)) m |= 1; if (!bit(1)) m |= 2; if (!bit(2)) m |= 4; if (!bit(3)) m |= 8; if (!bit(4)) m |= 0x10;
        U16(0xCC00401Cu) = static_cast<uint16_t>(m);
        return mask & 0x07FFFFFFu;                              // clrlwi 5: clear the five handled bits
    }
    if (group <= 7) {                                           // DSP: AI, ARAM, DSP
        uint16_t v = U16(0xCC00500Au) & 0xFFFAu & ~0x10u & ~0x40u & ~0x100u;       // rlwinm 0x1d,0x16: clear bits, then re-set below
        v = static_cast<uint16_t>(U16(0xCC00500Au) & ~((1u << 2) | 0x10u | 0x40u | 0x100u) );
        if (!bit(5)) v |= 0x10; if (!bit(6)) v |= 0x40; if (!bit(7)) v |= 0x100;
        U16(0xCC00500Au) = v;
        return mask & 0xF8FFFFFFu;                              // rlwinm 8,4: clears bits 5..7
    }
    if (group == 8) {                                           // 0xCC006C00
        uint32_t v = U32(0xCC006C00u) & ~0x2Du;
        if (!bit(8)) v |= 4;
        U32(0xCC006C00u) = v;
        return mask & 0xFF7FFFFFu;
    }
    if (group == 9 || group == 10 || group == 11 || group == 0xA || group == 0xB) {      // EXI channel 0 (0xCC006800)
        uint32_t v = U32(0xCC006800u) & ~0x2C10u & 0xFFFFD3EFu;
        if (!bit(9)) v |= 1; if (!bit(10)) v |= 4; if (!bit(11)) v |= 0x400;
        U32(0xCC006800u) = v;
        return mask & 0xFFEFFFFFu;
    }
    if (group >= 0xC && group <= 0xE) {                         // EXI channel 1 (0xCC006814)
        uint32_t v = U32(0xCC006814u) & ~0xC10u;
        if (!bit(12)) v |= 1; if (!bit(13)) v |= 4; if (!bit(14)) v |= 0x400;
        U32(0xCC006814u) = v;
        return mask & 0xFFFF1FFFu;
    }
    if (group == 0xF || group == 0x10) {                        // EXI channel 2 (0xCC006828)
        uint32_t v = U32(0xCC006828u) & ~0xFu;
        if (!bit(15)) v |= 1; if (!bit(16)) v |= 4;
        U32(0xCC006828u) = v;
        return mask & 0xFFFE7FFFu;
    }
    // groups 0x11..0x1A : processor-interface mask register 0xCC003004, one bit per source (inverted sense)
    uint32_t pi = 0xF0;
    if (!bit(17)) pi |= 0x800; if (!bit(20)) pi |= 8; if (!bit(21)) pi |= 4; if (!bit(22)) pi |= 2; if (!bit(23)) pi |= 1;
    if (!bit(24)) pi |= 0x100; if (!bit(25)) pi |= 0x1000; if (!bit(18)) pi |= 0x200; if (!bit(19)) pi |= 0x400; if (!bit(26)) pi |= 0x2000;
    U32(0xCC003004u) = pi;
    return mask & 0xFFFFFFE0u;                                  // (clears bits 27..31's counterpart; rlwinm 0x1b,0x10)
}
}
