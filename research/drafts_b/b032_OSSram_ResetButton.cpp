// UNVERIFIED draft. func_8008C0D4 = OSGetResetButtonState (0x8008C0D4), __OSInitSram (0x8008C504), __OSLockSram (0x8008C640),
// __OSLockSramEx (0x8008C69C), UnlockSram (0x8008C6F8).
#include "H_common.h"
extern "C" {

typedef int64_t OSTime;

// ---- OSGetResetButtonState (664 B)
// State kept at r13-0x7974 (button currently held), r13-0x7970 (last returned state), r13-0x7968/-0x7964 (time the press started, 64 bit),
// r13-0x7960/-0x795C (time of the last release).  Returns 1 while the button is considered pressed (including the 100 ms / 40 ms debounce windows and
// the "hold time" after a press that the IPL byte at 0x800030E3 selects), else 0.
int OSGetResetButtonState(void) {
    const int enabled = reinterpret_cast<int (*)(void)>(0x8008B060u)();
    const OSTime now = reinterpret_cast<OSTime (*)(void)>(0x8008E868u)();
    int state;
    const uint32_t bus_hz4 = U32(0x800000F8u) >> 2;                               // bus clock / 4 = timebase ticks per second
    OSTime &press_time    = *reinterpret_cast<OSTime *>(0x802613A0u - 0x7968u);
    OSTime &release_time  = *reinterpret_cast<OSTime *>(0x802613A0u - 0x7960u);
    uint32_t &held        = *reinterpret_cast<uint32_t *>(0x802613A0u - 0x7974u);
    uint32_t &last_state  = *reinterpret_cast<uint32_t *>(0x802613A0u - 0x7970u);
    if (!(U32(0xCC003000u) & 0x00010000u)) {                                      // PI interrupt cause bit 16 clear: button is down
        if (!held) {                                                              // new press
            held = 1;
            state = (press_time != 0) ? 1 : 0;
            release_time = now;
        } else {
            // still held: pressed if the debounce window (100 ms = bus_hz4/625 *... via the constants 0x431BDE83 / 100 / 8) has not elapsed since the release
            const uint32_t window = (static_cast<uint32_t>((uint64_t(0x431BDE83u) * bus_hz4) >> 32) >> 15) * 100u / 8u;
            state = (press_time != 0 && static_cast<uint64_t>(now - release_time) > window) ? 0 : 1;
            if (press_time == 0) state = 0;
        }
    } else if (held) {                                                            // just released
        held = 0;
        state = static_cast<int>(last_state);
        if (state != 0) { press_time = now; } else { press_time = 0; }
    } else if (press_time != 0) {                                                 // released earlier: hold the "pressed" result for 40 ms
        const uint32_t window = (static_cast<uint32_t>((uint64_t(0x10624DD3u) * bus_hz4) >> 32) >> 6) * 40u;
        state = (static_cast<uint64_t>(now - press_time) < window) ? 1 : (press_time = 0, 0);
    } else state = 0;
    last_state = static_cast<uint32_t>(state);
    // extra: IPL "reset hold" setting (0x800030E3 & 0x1F, in 60 ms units from OSInit time) forces state 1 for the first seconds after boot
    const uint32_t hold_units = U8(0x800030E3u) & 0x1Fu;
    if (hold_units != 0) {
        const OSTime boot = (static_cast<OSTime>(U32(0x802613A0u - 0x79C8u)) << 32) | U32(0x802613A0u - 0x79C4u);
        const OSTime limit = boot + static_cast<OSTime>(hold_units * 60u) * (U32(0x800000F8u) >> 2);
        if (limit > now) {
            const OSTime elapsed = now - limit;
            const OSTime seconds = reinterpret_cast<OSTime (*)(OSTime, OSTime)>(0x8007FF50u)(elapsed, 0);   // divided by timebase via the 64-bit helper (two calls)
            (void)seconds;
            state = 1;
        }
    }
    reinterpret_cast<void (*)(int)>(0x8008B088u)(enabled);
    return state;
}

// ---- SRAM image (0x40 bytes at 0x801ED6A0) plus bookkeeping words:  +0x40 sync size, +0x44 saved interrupt state, +0x48 locked, +0x4C result
static const uint32_t kSram = 0x801ED6A0u;

// ---- __OSInitSram (316 B): reads the 0x40-byte SRAM through EXI channel 0 / device 1 (command 0x20000100)
void __OSInitSram(void) {
    U32(kSram + 0x44) = 0; U32(kSram + 0x48) = 0;
    reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x80089CF4u)(kSram, 0x40);                // DCInvalidateRange
    int failed;
    if (!reinterpret_cast<int (*)(int, int, void *)>(0x80090314u)(0, 1, nullptr)) failed = 1;          // EXILock(chan 0, dev 1)
    else if (!reinterpret_cast<int (*)(int, int, int)>(0x8008FB54u)(0, 1, 3)) { reinterpret_cast<void (*)(int)>(0x80090408u)(0); failed = 1; }   // EXISelect
    else {
        uint32_t command = 0x20000100u;                                                       // read, address 0x100
        int err = !reinterpret_cast<int (*)(int, void *, int, int, int)>(0x8008EFECu)(0, &command, 4, 1, 0);       // EXIImm (write command)
        err |= !reinterpret_cast<int (*)(int)>(0x8008F3D4u)(0);                              // EXISync
        err |= !reinterpret_cast<int (*)(int, void *, int, int, int)>(0x8008F2E8u)(0, reinterpret_cast<void *>(kSram), 0x40, 0, 0);   // EXIDma read 0x40 bytes
        err |= !reinterpret_cast<int (*)(int)>(0x8008F3D4u)(0);
        err |= !reinterpret_cast<int (*)(int)>(0x8008FC80u)(0);                              // EXIDeselect
        reinterpret_cast<void (*)(int)>(0x80090408u)(0);                                     // EXIUnlock
        failed = err;
    }
    U32(kSram + 0x4C) = failed ? 0 : 1;                                                      // sync status
    U32(kSram + 0x40) = 0x40;
    reinterpret_cast<void (*)(void)>(0x8008CCE0u)();                                         // OSGetGbsMode (updates the cached mode)
    reinterpret_cast<void (*)(void)>(0x8008CD50u)();                                         // OSSetGbsMode
}

// ---- __OSLockSram: returns the SRAM image or NULL when already locked
void *__OSLockSram(void) {
    const uint32_t ie = reinterpret_cast<uint32_t (*)(void)>(0x8008B060u)();
    if (U32(kSram + 0x48) != 0) { reinterpret_cast<void (*)(uint32_t)>(0x8008B088u)(ie); return nullptr; }
    U32(kSram + 0x44) = ie; U32(kSram + 0x48) = 1;
    return reinterpret_cast<void *>(kSram);
}
// ---- __OSLockSramEx: same but returns the extended area at +0x14
void *__OSLockSramEx(void) {
    const uint32_t ie = reinterpret_cast<uint32_t (*)(void)>(0x8008B060u)();
    if (U32(kSram + 0x48) != 0) { reinterpret_cast<void (*)(uint32_t)>(0x8008B088u)(ie); return nullptr; }
    U32(kSram + 0x44) = ie; U32(kSram + 0x48) = 1;
    return reinterpret_cast<void *>(kSram + 0x14);
}

// ---- UnlockSram(commit = r3, offset = r4) : recompute checksums over the first 0x14.. halfwords and (if `commit`) write dirty bytes back through EXI.
int UnlockSram(int commit, uint32_t write_offset) {
    int result = 0;
    if (commit) {
        if (write_offset == 0) {                                                             // header modified: recompute the two checksums
            uint8_t &flags = U8(kSram + 0x13);
            if ((flags & 3u) > 2) flags &= ~3u;                                             // sanitise the sound/video mode bits
            uint16_t sum = 0, inv = 0;
            for (const volatile uint16_t *p = reinterpret_cast<volatile uint16_t *>(kSram + 0xC); p < reinterpret_cast<volatile uint16_t *>(kSram + 0x14); ++p) { sum = static_cast<uint16_t>(sum + *p); inv = static_cast<uint16_t>(inv + ~*p); }
            U16(kSram + 0) = sum; U16(kSram + 2) = inv;
        }
        if (write_offset < U32(kSram + 0x40)) U32(kSram + 0x40) = write_offset;              // lowest dirty offset
        if (U32(kSram + 0x40) <= 0x14) {                                                    // header touched: clear the language-dependent halfword when it equals 0x5000/0xC0 patterns
            const uint16_t h = U16(kSram + 0x3C);
            if ((h & 0x7000u) == 0x5000u || (h & 0x00C0u) == 0x00C0u) U16(kSram + 0x14 + 0x28) = 0;
        }
        const uint32_t from = U32(kSram + 0x40);
        // write the dirty tail through EXI channel 0 / device 1: command (offset << 6 | 0x100 | 0xA0000000)
        int err = 0;
        if (!reinterpret_cast<int (*)(int, int, void *)>(0x80090314u)(0, 1, nullptr)) result = 0;
        else if (!reinterpret_cast<int (*)(int, int, int)>(0x8008FB54u)(0, 1, 3)) { reinterpret_cast<void (*)(int)>(0x80090408u)(0); result = 0; }
        else {
            uint32_t command = 0xA0000000u | (from << 6) | 0x100u;
            err |= !reinterpret_cast<int (*)(int, void *, int, int, int)>(0x8008EFECu)(0, &command, 4, 1, 0);
            err |= !reinterpret_cast<int (*)(int)>(0x8008F3D4u)(0);
            err |= !reinterpret_cast<int (*)(int, void *, int, int, int)>(0x8008F248u)(0, reinterpret_cast<void *>(kSram + from), 0x40 - from, 1, 0);   // EXIImmEx write
            err |= !reinterpret_cast<int (*)(int)>(0x8008FC80u)(0);
            reinterpret_cast<void (*)(int)>(0x80090408u)(0);
            result = !err;
        }
        U32(kSram + 0x4C) = result;
        if (result) U32(kSram + 0x40) = 0x40;                                                // everything clean again
    }
    U32(kSram + 0x48) = 0;                                                                   // unlock
    reinterpret_cast<void (*)(uint32_t)>(0x8008B088u)(U32(kSram + 0x44));                    // OSRestoreInterrupts
    return static_cast<int>(U32(kSram + 0x4C));
}
}
