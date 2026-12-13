// UNVERIFIED draft. func_800CDC6C (0x800CDC6C, ~0x4C0 B plus the shared epilogue at 0x800CE97C): converts a voice mix request (levels in 1/10 dB-ish steps)
// into the DSP mix coefficients and publishes them to the voice. Also covers func_800CEAE8 (0x800CEAE8): release the mix slot of a voice.
// Mix slot: 0x80243580 + voice->index * 0x60.  Slot fields: +0 voice, +4 flags (bit0 = aux A on, bit1 = aux B on, bit2 = mute), +8 input level,
// +0x0C aux A level, +0x10 aux B level, +0x14 / +0x18 / +0x1C / +0x20 / +0x24 / +0x28 / +0x2C / +0x30 / +0x34 : pan levels (see per-mode sums),
// +0x38..+0x5C : output attenuation words (u16) computed here.
// Attenuation lookup: lvl <= -0x388 -> 0 ; lvl >= 0x3C -> 0xFF64 ; else u16 table at (0x80190000 - 0x1C30 + 0x710)[lvl].
#include "H_common.h"
extern "C" {

#define SD(off) U32(0x802613A0u + (off))

static inline uint16_t atten(int32_t lvl) {
    if (lvl <= -0x388) return 0;
    if (lvl >= 0x3C) return 0xFF64;
    return U16(0x80190000u - 0x1C30u + 0x710u + static_cast<uint32_t>(lvl) * 2);
}

// func_800CDC6C(voice = r3, flags = r4, input_level = r5, a = r6 .. e = r10) ; the slot gets: voice, flags & 7, level and the five extra levels
void func_800CDC6C(uint8_t *voice, uint32_t flags, int32_t level, int32_t l0, int32_t l1, int32_t l2, int32_t l3, int32_t l4) {
    uint8_t *const slot = reinterpret_cast<uint8_t *>(0x80243580u) + U32(reinterpret_cast<uint32_t>(voice) + 0x18) * 0x60;
    auto S32 = [&](uint32_t off) -> int32_t & { return *reinterpret_cast<int32_t *>(slot + off); };
    auto S16 = [&](uint32_t off) -> uint16_t & { return *reinterpret_cast<uint16_t *>(slot + off); };
    S32(0) = reinterpret_cast<uint32_t>(voice); S32(4) = flags & 7; S32(8) = level;
    S32(0xC) = l0; S32(0x10) = l1; S32(0x14) = l2; S32(0x18) = l3; S32(0x1C) = l4;
    reinterpret_cast<void (*)(void *)>(0x800CDAD4u)(slot);                               // derive the remaining slot fields (+0x20..+0x34)
    S16(0x38) = (S32(4) & 4) ? 0 : atten(level);
    const uint32_t mode = SD(-0x7500);                                                   // mixer mode: 0 stereo, 1 stereo+aux, 2 surround, 3 dolby
    const bool auxA = (S32(4) & 1) != 0, auxB = (S32(4) & 2) != 0;
    if (mode == 0) {
        S16(0x3C) = atten(S32(0x1C) + S32(0x28)); S16(0x40) = atten(S32(0x1C) + S32(0x28)); S16(0x44) = atten(S32(0x2C) - 0x1E + S32(0x1C));
        if (auxA) { S16(0x48) = atten(S32(0xC) + S32(0x28)); S16(0x4C) = atten(S32(0xC) + S32(0x28)); S16(0x50) = atten(S32(0x2C) - 0x1E + S32(0xC)); }
        else      { S16(0x48) = atten(S32(0x1C) + S32(0xC) + S32(0x28)); S16(0x4C) = S16(0x48); S16(0x50) = atten(S32(0x2C) + S32(0xC) - 0x1E + S32(0x1C)); }
        if (auxB) { S16(0x54) = atten(S32(0x10) + S32(0x28)); S16(0x58) = S16(0x54); S16(0x5C) = atten(S32(0x2C) - 0x1E + S32(0x10)); }
        else      { S16(0x54) = atten(S32(0x10) + S32(0x28) + S32(0x1C)); S16(0x58) = S16(0x54); S16(0x5C) = atten(S32(0x2C) + S32(0x10) - 0x1E + S32(0x1C)); }
    } else if (mode == 1) {                                                              // stereo with separate left/right pans (+0x20 / +0x24)
        S16(0x3C) = atten(S32(0x1C) + S32(0x28) + S32(0x20)); S16(0x40) = atten(S32(0x1C) + S32(0x28) + S32(0x24)); S16(0x44) = atten(S32(0x2C) - 0x1E + S32(0x1C));
        if (auxA) { S16(0x48) = atten(S32(0xC) + S32(0x28) + S32(0x20)); S16(0x4C) = atten(S32(0xC) + S32(0x28) + S32(0x24)); S16(0x50) = atten(S32(0x2C) - 0x1E + S32(0xC)); }
        else      { S16(0x48) = atten(S32(0xC) + S32(0x28) + S32(0x20) + S32(0x1C)); S16(0x4C) = atten(S32(0xC) + S32(0x28) + S32(0x24) + S32(0x1C)); S16(0x50) = atten(S32(0x2C) + S32(0xC) - 0x1E + S32(0x1C)); }
        if (auxB) { S16(0x54) = atten(S32(0x10) + S32(0x28) + S32(0x20)); S16(0x58) = atten(S32(0x10) + S32(0x28) + S32(0x24)); S16(0x5C) = atten(S32(0x2C) - 0x1E + S32(0x10)); }
        else      { S16(0x54) = atten(S32(0x10) + S32(0x28) + S32(0x20) + S32(0x1C)); S16(0x58) = atten(S32(0x10) + S32(0x28) + S32(0x24) + S32(0x1C)); S16(0x5C) = atten(S32(0x2C) + S32(0x10) - 0x1E + S32(0x1C)); }
    } else if (mode == 3) {                                                              // surround / 5-channel: +0x20..+0x34 hold the five pan terms
        S16(0x3C) = atten(S32(0x1C) + S32(0x28) + S32(0x20)); S16(0x40) = atten(S32(0x1C) + S32(0x28) + S32(0x24));
        S16(0x54) = atten(S32(0x1C) + S32(0x2C) + S32(0x30)); S16(0x58) = atten(S32(0x1C) + S32(0x2C) + S32(0x34));
        if (auxA) { S16(0x48) = atten(S32(0xC) + S32(0x28) + S32(0x20)); S16(0x4C) = atten(S32(0xC) + S32(0x28) + S32(0x24)); S16(0x50) = atten(S32(0xC) + S32(0x2C) + S32(0x30)); S16(0x5C) = atten(S32(0xC) + S32(0x2C) + S32(0x34)); }
        else      { S16(0x48) = atten(S32(0xC) + S32(0x28) + S32(0x20) + S32(0x1C)); S16(0x4C) = atten(S32(0xC) + S32(0x28) + S32(0x24) + S32(0x1C)); S16(0x50) = atten(S32(0xC) + S32(0x2C) + S32(0x30) + S32(0x1C)); S16(0x5C) = atten(S32(0xC) + S32(0x2C) + S32(0x34) + S32(0x1C)); }
    }
    // publish: write the six (zero, attenuation) halfword pairs into the voice mix block and set the dirty bits that changed
    const uint32_t ie = reinterpret_cast<uint32_t (*)(void)>(0x8008B060u)();             // OSDisableInterrupts
    uint16_t *out = reinterpret_cast<uint16_t *>(voice + 0x14A);
    U16(reinterpret_cast<uint32_t>(voice) + 0x19C) = S16(0x38); U16(reinterpret_cast<uint32_t>(voice) + 0x19E) = 0;
    static const struct { uint32_t off; uint32_t bit; } kPairs[] = {
        {0x3C, 0x001}, {0x40, 0x002}, {0x48, 0x010}, {0x4C, 0x020}, {0x54, 0x200}, {0x58, 0x400}, {0x5C, 0x1000}, {0x44, 0x004}, {0x50, 0x080},
    };
    uint32_t mask = 0;
    for (int i = 0; i < 8; ++i) {                                                        // the first pair is at +0x14A / +0x14C, then every 4 bytes
        out[i * 2] = 0; out[i * 2 + 1] = S16(kPairs[i].off);
        if (S16(kPairs[i].off) != 0) mask |= kPairs[i].bit;
    }
    out[16] = 0;
    U16(reinterpret_cast<uint32_t>(voice) + 0x144) = static_cast<uint16_t>(mask);
    U32(reinterpret_cast<uint32_t>(voice) + 0x1C) |= 0x212;                              // mark mix + volume groups dirty
    reinterpret_cast<void (*)(uint32_t)>(0x8008B088u)(ie);                               // OSRestoreInterrupts
}

void func_800CEAE8(uint8_t *voice) {                                                     // detach the mix slot
    U32(0x80243580u + U32(reinterpret_cast<uint32_t>(voice) + 0x18) * 0x60) = 0;
}
}
