// UNVERIFIED draft. __OSMaskInterrupts (0x8008B428), __OSUnmaskInterrupts (0x8008B4B0), __OSDispatchInterrupt (0x8008B538),
// ExternalInterruptHandler (0x8008B87C).
#include "H_common.h"
extern "C" {

#define PREV_INT_MASK  U32(0x800000C4u)
#define CURR_INT_MASK  U32(0x800000C8u)

// ---- __OSMaskInterrupts(mask): returns the previous mask
uint32_t __OSMaskInterrupts(uint32_t mask) {
    const int enabled = reinterpret_cast<int (*)(void)>(0x8008B060u)();                 // OSDisableInterrupts
    const uint32_t prev = PREV_INT_MASK, curr = CURR_INT_MASK;
    uint32_t pending = mask & ~(prev | curr);                                            // bits that were not yet masked
    PREV_INT_MASK = prev | mask;
    const uint32_t combined = (prev | mask) | curr;
    while (pending != 0) pending = SetInterruptMask(pending, combined);                  // func_8008B150 until all groups are programmed
    reinterpret_cast<void (*)(int)>(0x8008B088u)(enabled);                               // OSRestoreInterrupts
    return prev;
}

// ---- __OSUnmaskInterrupts(mask): returns the previous mask
uint32_t __OSUnmaskInterrupts(uint32_t mask) {
    const int enabled = reinterpret_cast<int (*)(void)>(0x8008B060u)();
    const uint32_t prev = PREV_INT_MASK, curr = CURR_INT_MASK;
    uint32_t pending = mask & (prev | curr);                                             // bits that were masked
    PREV_INT_MASK = prev & ~mask;
    const uint32_t combined = (prev & ~mask) | curr;
    while (pending != 0) pending = SetInterruptMask(pending, combined);
    reinterpret_cast<void (*)(int)>(0x8008B088u)(enabled);
    return prev;
}

// ---- __OSDispatchInterrupt(exception = r3, context = r4)
// Reads the processor-interface interrupt cause (0xCC003000, low 15 bits... masked with 0xFFFF7FFF) and the PI mask (0xCC003004).  If nothing
// unmasked is pending the interrupted context is resumed.  Otherwise it builds an OS interrupt bitmap from the individual sources:
//   PI cause bit 7  -> memory controller (0xCC00401E: bits 0..4 -> 0x80000000>>n)
//   PI cause bit 6  -> DSP (0xCC00500A: 0x08 -> 0x04000000, 0x20 -> 0x02000000, 0x80 -> 0x01000000)
//   PI cause bit 5  -> AI (0xCC006C00 bit 3 -> 0x00800000)
//   PI cause bit 4  -> EXI ch0/1/2 (0xCC006800 / 6814 / 6828: bits 1/3/11 -> 0x400000/0x200000/0x100000 ; 0x80000/0x40000/0x20000 ; 0x10000 / 0x8000)
//   plus single bits: 0x2000->0x20, 0x1000->0x40, 0x400->0x1000, 0x200->0x2000, 0x100->0x80, 0x8->0x800, 0x4->0x400, 0x2->0x200, 0x800->0x4000, 0x1->0x100
// The result is filtered with ~(PrevIntMask | CurrIntMask); the highest set bit (cntlzw over the table at 0x801852D8) selects the handler from the
// interrupt handler table; handlers for numbers > 4 record the interrupt (r13-0x7998 number, time, SRR0) for the crash report.
void __OSDispatchInterrupt(uint32_t exception, OSContext *context) {
    (void)exception;
    uint32_t cause = U32(0xCC003000u) & 0xFFFF7FFFu;
    if (cause == 0 || (cause & U32(0xCC003004u)) == 0) { reinterpret_cast<void (*)(OSContext *)>(0x8008A480u)(context); return; }   // OSLoadContext
    uint32_t bits = 0;
    if (cause & 0x80) { const uint16_t m = U16(0xCC00401Eu);
        if (m & 1) bits |= 0x80000000u; if (m & 2) bits |= 0x40000000u; if (m & 4) bits |= 0x20000000u; if (m & 8) bits |= 0x10000000u; if (m & 0x10) bits |= 0x08000000u; }
    if (cause & 0x40) { const uint16_t d = U16(0xCC00500Au);
        if (d & 0x08) bits |= 0x04000000u; if (d & 0x20) bits |= 0x02000000u; if (d & 0x80) bits |= 0x01000000u; }
    if ((cause & 0x20) && (U32(0xCC006C00u) & 8u)) bits |= 0x00800000u;
    if (cause & 0x10) {
        const uint32_t e0 = U32(0xCC006800u), e1 = U32(0xCC006814u), e2 = U32(0xCC006828u);
        if (e0 & 2) bits |= 0x00400000u; if (e0 & 8) bits |= 0x00200000u; if (e0 & 0x800) bits |= 0x00100000u;
        if (e1 & 2) bits |= 0x00080000u; if (e1 & 8) bits |= 0x00040000u; if (e1 & 0x800) bits |= 0x00020000u;
        if (e2 & 2) bits |= 0x00010000u; if (e2 & 8) bits |= 0x00008000u;
    }
    if (cause & 0x2000) bits |= 0x20;   if (cause & 0x1000) bits |= 0x40;   if (cause & 0x400) bits |= 0x1000;  if (cause & 0x200) bits |= 0x2000;
    if (cause & 0x100)  bits |= 0x80;   if (cause & 0x08)   bits |= 0x800;  if (cause & 0x04)  bits |= 0x400;   if (cause & 0x02)  bits |= 0x200;
    if (cause & 0x800)  bits |= 0x4000; if (cause & 0x01)   bits |= 0x100;
    bits &= ~(PREV_INT_MASK | CURR_INT_MASK);
    if (bits != 0) {
        int index = 0;
        for (const uint32_t *p = reinterpret_cast<const uint32_t *>(0x801852D8u); ; ++p) {      // priority groups: find the group with a pending bit
            uint32_t hit = bits & *p;
            if (hit) { index = static_cast<int16_t>(clz32(hit)); break; }
        }
        void (*handler)(int, OSContext *) = reinterpret_cast<void (*(*)[1])(int, OSContext *)>(U32(0x802613A0u - 0x79A0u))[index][0];
        if (handler != nullptr) {
            if (index > 4) {                                                // not a hardware-error interrupt: remember it
                S16(0x802613A0u - 0x7998u) = static_cast<int16_t>(index);
                const uint64_t t = reinterpret_cast<uint64_t (*)(void)>(0x8008E848u)();
                U32(0x802613A0u - 0x7990u) = static_cast<uint32_t>(t >> 32); U32(0x802613A0u - 0x798Cu) = static_cast<uint32_t>(t);
                U32(0x802613A0u - 0x799Cu) = context->srr0;
            }
            reinterpret_cast<void (*)(void)>(0x8008D004u)();                // OSDisableScheduler
            handler(index, context);
            reinterpret_cast<void (*)(void)>(0x8008D044u)();                // OSEnableScheduler
            reinterpret_cast<void (*)(void)>(0x8008D510u)();                // __OSReschedule
        }
    }
    reinterpret_cast<void (*)(OSContext *)>(0x8008A480u)(context);          // OSLoadContext: resume
}

// ---- ExternalInterruptHandler (0x8008B87C): saves r0-r2, r6-r31, GQR1-7 into the interrupted context (r4) and enters __OSDispatchInterrupt with
// a fresh 8-byte stack link (`stwu r1,-8(r1); b 0x8008B538`).
void ExternalInterruptHandler(uint32_t exception, OSContext *context);   // assembly trampoline: body identical to OSDefaultExceptionHandler's prologue
}
