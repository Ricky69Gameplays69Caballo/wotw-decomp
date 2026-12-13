// UNVERIFIED draft. SRAM accessors: OSGetSoundMode (0x8008CA8C), OSSetSoundMode (0x8008CB0C), OSGetWirelessID (0x8008CBB0),
// OSSetWirelessID (0x8008CC34), OSGetGbsMode (0x8008CCE0), OSSetGbsMode (0x8008CD50).
// Each locks the SRAM image (0x801ED6A0) with the same prologue as __OSLockSram, reads/modifies a field and calls UnlockSram(commit, offset).
#include "H_common.h"
extern "C" {

static const uint32_t kSram = 0x801ED6A0u;
static int lock_sram() {                                  // common prologue: returns 1 when it took the lock, 0 when already locked
    const uint32_t ie = reinterpret_cast<uint32_t (*)(void)>(0x8008B060u)();
    if (U32(kSram + 0x48) != 0) { reinterpret_cast<void (*)(uint32_t)>(0x8008B088u)(ie); return 0; }
    U32(kSram + 0x44) = ie; U32(kSram + 0x48) = 1;
    return 1;
}
static int UnlockSram(int commit, uint32_t offset) { return reinterpret_cast<int (*)(int, uint32_t)>(0x8008C6F8u)(commit, offset); }

// ---- 0x8008CA8C : reports whether bit 2 of the flag byte at sram+0x13 is set (stereo output), 1 or 0
uint32_t OSGetSoundMode(void) {
    uint32_t result = 0;
    if (lock_sram()) result = (U8(kSram + 0x13) & 4u) ? 1u : 0u;
    UnlockSram(0, 0);
    return result;
}

// ---- 0x8008CB0C : stores `mode` (1 = stereo) as bit 6 of the byte at sram+0x11; commits only when it changed
void OSSetSoundMode(uint32_t mode) {
    const uint32_t bit = (mode << 6) & 0x40u;
    if (!lock_sram()) return;                              // already locked: the original returns the lock failure through r31 = 0 (no effect)
    const uint8_t flags = U8(kSram + 0x11);
    if (bit == (flags & 0x40u)) { UnlockSram(0, 0); return; }
    U8(kSram + 0x11) = static_cast<uint8_t>((flags & ~0x40u) | bit);
    UnlockSram(1, 0);
}

// ---- 0x8008CBB0 : OSGetWirelessID(channel): halfword at (sram+0x14) + 0x1C + 2*channel
uint16_t OSGetWirelessID(int32_t channel) {
    uint16_t id = 0;
    if (lock_sram()) id = U16(kSram + 0x14 + 0x1C + 2u * static_cast<uint32_t>(channel));
    UnlockSram(0, 0x14);
    return id;
}

// ---- 0x8008CC34 : OSSetWirelessID(channel, id): writes the halfword when it differs and commits from offset 0x14
void OSSetWirelessID(int32_t channel, uint16_t id) {
    if (!lock_sram()) return;
    volatile uint16_t &slot = U16(kSram + 0x14 + 0x1C + 2u * static_cast<uint32_t>(channel));
    if (slot != id) { slot = id; UnlockSram(1, 0x14); }
    else UnlockSram(0, 0x14);
}

// ---- 0x8008CCE0 : OSGetGbsMode: halfword at sram+0x14+0x28
uint16_t OSGetGbsMode(void) {
    uint16_t mode = 0;
    if (lock_sram()) mode = U16(kSram + 0x14 + 0x28);
    UnlockSram(0, 0x14);
    return mode;
}

// ---- 0x8008CD50 : OSSetGbsMode(mode): values whose top bits equal 0x5000 or whose low bits equal 0xC0 are replaced by 0
void OSSetGbsMode(uint16_t mode) {
    uint32_t value = mode;
    if ((value & 0x7000u) == 0x5000u || (value & 0x00C0u) == 0x00C0u) value = 0;
    if (!lock_sram()) return;
    volatile uint16_t &slot = U16(kSram + 0x14 + 0x28);
    if (static_cast<uint16_t>(value) == slot) UnlockSram(0, 0x14);
    else { slot = static_cast<uint16_t>(value); UnlockSram(1, 0x14); }
}

// ---- asm_region_8008CE08 (the tail after OSSetGbsMode, part of the next routine): HID0 |= 8 (instruction cache flash invalidate pulse) around an rfi
void asm_region_8008CE08(void) {
    const uint32_t hid0 = mfspr(0x3F0);
    mtspr(0x3F0, hid0 | 8u); isync(); sync();
    mtspr(0x3F0, hid0);
    rfi();
}
}
