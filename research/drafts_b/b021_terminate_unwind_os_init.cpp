// UNVERIFIED draft. __terminate (0x80088114), func_8008820C (C++ EH unwind/throw dispatcher), __OSFPRInit (0x800884D4), ClearArena (0x80088624).
#include "H_common.h"
extern "C" {

// ---- __terminate (44 B): calls the installed terminate handler (a function pointer at 0x801843A0) and returns.
void __terminate(void) { reinterpret_cast<void (*)(void)>(U32(0x801843A0u))(); }

// ---- func_8008820C (436 B + frame 0x738): C++ exception propagation helper (CodeWarrior "__throw" style).
// It allocates a 0x738-byte frame, saves f14..f31 and r14..r31, then
//   1. obtains the current exception record via the hook at 0x801843A4 (returns record in r3, stored at frame+0x648);
//   2. walks the destructor action list of the record: while the record's chain (record+4 -> +4) is non-empty it builds an unwind context
//      (frame+8) with the resume address 0x80088300-style trampoline (r9 = 0x8008282F0 constant 0x80090000-0x7D10), calls each pending
//      cleanup action  action->fn(action->object, 2)  (r4 = 2: destroy and delete), unlinking it first;
//   3. if the record has no handler (record+8 == 0) or the handler chain is empty, calls __terminate (0x80088114);
//   4. otherwise it pops the catch frame: loads the saved context from the top of the handler stack, restores r31/r1 and branches to the
//      handler's resume address with CTR (`bctr`).
// The bookkeeping uses these layouts:  record: [+0] ?, [+4] pointer to cleanup chain head slot, [+8] handler stack top ;  action: [0] next, [4] fn, [8] object.
void func_8008820C(void) {
    uint32_t record = reinterpret_cast<uint32_t (*)(void)>(U32(0x801843A4u))();
    uint32_t chain_slot = record + 4u;
    uint32_t chain = U32(record + 4u);
    uint32_t pending_slot = chain + 4u;
    if (U32(chain + 4u) != 0u) {                                         // there are cleanup actions to run
        // set up an unwind context at the frame and invoke every pending cleanup action in order
        uint32_t action = U32(pending_slot);
        while (action != 0u) {
            const uint32_t next = U32(action);
            U32(pending_slot) = next;
            reinterpret_cast<void (*)(uint32_t, uint32_t)>(U32(action + 4u))(U32(action + 8u), 2u);   // fn(object, 2)
            action = U32(pending_slot);
        }
        U32(chain_slot) = U32(chain);
    }
    if (U32(record + 8u) == 0u || U32(U32(chain_slot)) == 0u) { __terminate(); return; }
    // pop the catch frame and resume at the handler
    const uint32_t top = U32(chain_slot);
    U32(chain_slot) = U32(top);
    resume_at_handler(/*r31=*/U32(top + 8u), /*r1=*/U32(top + 0xC + 8u + 4u), /*ctr=*/U32(top + 8u + 4u));
}

// ---- __OSFPRInit (296 B): enable the FPU, clear all paired-single halves (psq_l/ps_merge from a zero block) when HID2[PSE] is set,
// then fill f0..f31 with the 0.0 constant at r13-0x79F0 and load FPSCR from it.
void __OSFPRInit(void) {
    mtmsr(mfmsr() | 0x2000u);                                            // MSR[FP]
    if (((mfspr(0x398) >> 29) & 1u) != 0u) {                             // HID2[PSE]
        const uint32_t zero_block = 0x80260000u - 0x6648u;               // 8-byte zero pair at 0x8025 99B8
        psq_l(0, zero_block, 0, 0);                                      // ps0 := (0,0)
        for (unsigned i = 1; i < 32; ++i) ps_merge00_from_zero(i);       // ps_i := ps0 (0x10200090 .. 0x13E00090 = ps_merge00 f_i,f0,f0)
    }
    const double zero = *reinterpret_cast<volatile double *>(0x802613A0u - 0x79F0u);
    for (unsigned i = 0; i < 32; ++i) fpr[i] = zero;
    mtfsf(0xFF, zero);
}

// ---- ClearArena (296 B): zero the usable part of the OS arena at boot.
//   __OSGetResetCode-style test (0x8008BFB0 returns the reset code); if the code is exactly 0x80000000 (cold boot) the whole arena
//   [arena_lo, arena_hi) is cleared, otherwise the "preserved region" recorded in the low-memory block (0x802E0000-0x2010 / -0x2014) is skipped.
void ClearArena(void) {
    const uint32_t reset_code = reinterpret_cast<uint32_t (*)(void)>(0x8008BFB0u)();
    typedef void *(*Memset)(void *, int, uint32_t);
    const Memset memset_ = reinterpret_cast<Memset>(0x80082874u);
    const uint32_t arena_hi = reinterpret_cast<uint32_t (*)(void)>(0x80089A2Cu)();   // OSGetArenaHi
    uint32_t arena_lo = reinterpret_cast<uint32_t (*)(void)>(0x80089A34u)();         // OSGetArenaLo
    auto &preserve_size = *reinterpret_cast<volatile uint32_t *>(0x802613A0u - 0x79D8u);   // r13-0x79D8
    auto &preserve_end  = *reinterpret_cast<volatile uint32_t *>(0x802613A0u - 0x79D4u);   // r13-0x79D4
    if (reset_code == 0x80000000u) {                                     // addis r0,r3,-0x8000 == 0
        preserve_end = 0; preserve_size = 0;
        memset_(reinterpret_cast<void *>(arena_lo), 0, arena_hi - arena_lo);
        return;
    }
    const uint32_t saved_end  = U32(0x802D0000u - 0x2010u);              // lis r4,-0x7ed0  (0x80300000) ... -0x2010
    const uint32_t saved_size = U32(0x802D0000u - 0x2014u);
    preserve_end = saved_end; preserve_size = saved_size;
    if (saved_end == 0u) { memset_(reinterpret_cast<void *>(arena_lo), 0, arena_hi - arena_lo); return; }
    if (arena_lo >= saved_end) return;                                   // arena entirely beyond the preserved block
    if (arena_hi <= saved_end) { memset_(reinterpret_cast<void *>(arena_lo), 0, arena_hi - arena_lo); return; }
    memset_(reinterpret_cast<void *>(arena_lo), 0, saved_end - arena_lo);                      // clear below the preserved end
    if (arena_hi > saved_size) memset_(reinterpret_cast<void *>(saved_size), 0, arena_hi - saved_size);   // and above the preserved size
}
}
