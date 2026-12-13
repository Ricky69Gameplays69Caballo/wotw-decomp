// UNVERIFIED draft. func_800CECA8 (0x800CECA8, ~0x87C B): per-frame mix update for the 64 mix slots (slot = 0x80243580 + i*0x60, see b073_AX_set_mix.cpp).
// Slot words: +0 voice, +4 flags (bit31 = commit targets, bit30 = recompute, bit29 = mute-pending, bit28 = level-pending, bit27 = pan-pending, bit2 = mute,
// bit1 = aux B, bit0 = aux A), +8 input level; level fields +0x0C/+0x10/+0x1C (aux A / aux B / pan) and +0x20..+0x34, +0x28/+0x2C (mode specific).
// Attenuation halfwords: current at +0x38,+0x3C,+0x40,+...,+0x5C ; targets one halfword above (+0x3A,+0x3E,...).  The step sent to the DSP is (target-current)/160.
// Also covers the small slot setters func_800CEB08 / func_800CEB30 / func_800CEB58 and the tail that moves the global DSP gain index (r13-0x7508 -> r13-0x7504).
#include "H_common.h"
extern "C" {

#define SD(off) U32(0x802613A0u + (off))

static inline uint16_t atten(int32_t lvl) {
    if (lvl <= -0x388) return 0;
    if (lvl >= 0x3C) return 0xFF64;
    return U16(0x80190000u - 0x1C30u + 0x710u + static_cast<uint32_t>(lvl) * 2);
}
extern void recompute_targets(uint8_t *slot);                // same per-mode sums as in func_800CDC6C but stored into the target halfwords (+0x3E,+0x42,...)

static inline int16_t ramp_step(uint16_t cur, uint16_t tgt) {     // 0x66666667 * diff >> 6 : diff / 160 (sign corrected)
    int32_t d = static_cast<int32_t>(tgt) - static_cast<int32_t>(cur);
    int32_t q = static_cast<int32_t>((static_cast<int64_t>(0x66666667) * d) >> 32) >> 6;
    q += static_cast<uint32_t>(q) >> 31;
    return static_cast<int16_t>(q);
}

void func_800CECA8(void) {
    for (uint32_t i = 0; i < 0x40; ++i) {
        uint8_t *const slot = reinterpret_cast<uint8_t *>(0x80243580u) + i * 0x60;
        uint8_t *const voice = reinterpret_cast<uint8_t *>(U32(reinterpret_cast<uint32_t>(slot)));
        if (voice == nullptr) continue;
        auto S32 = [&](uint32_t off) -> uint32_t & { return *reinterpret_cast<uint32_t *>(slot + off); };
        auto S16 = [&](uint32_t off) -> uint16_t & { return *reinterpret_cast<uint16_t *>(slot + off); };
        bool main_changed = false, mix_changed = false;
        uint32_t mask = 0;
        if (S32(4) & 0x20000000u) { S16(0x38) = S16(0x3A); main_changed = true; S32(4) &= ~0x20000000u; }               // snap main level to its target
        if (S32(4) & 0x10000000u) {                                                                                        // new input level
            S16(0x3A) = (S32(4) & 4) ? 0 : atten(static_cast<int32_t>(S32(8)));
            S32(4) &= ~0x10000000u; S32(4) |= 0x08000000u; main_changed = true;
        }
        if (S32(4) & 0x80000000u) {                                                                                        // commit: current := target for all nine pairs
            for (uint32_t o = 0x3C; o <= 0x5C; o += 4) S16(o) = S16(o + 2);
            mix_changed = true; S32(4) &= 0x7FFFFFFFu;
        }
        if (S32(4) & 0x40000000u) {                                                                                        // recompute targets from the slot's level fields
            recompute_targets(slot);                                                                                       // mode-specific sums (r13-0x7500 = 0..3), identical to b073
            mix_changed = true;
            S32(4) &= ~0x40000000u; S32(4) |= 0x80000000u;
        }
        if (main_changed) {                                                                                                // send main attenuation + step
            U16(reinterpret_cast<uint32_t>(voice) + 0x19C) = S16(0x38);
            U16(reinterpret_cast<uint32_t>(voice) + 0x19E) = static_cast<uint16_t>(ramp_step(S16(0x38), S16(0x3A)));
            U32(reinterpret_cast<uint32_t>(voice) + 0x1C) |= 0x200;
        }
        if (mix_changed) {                                                                                                 // nine (current, step) pairs in the voice's mix block
            static const struct { uint16_t cur; uint16_t bit_cur; uint16_t bit_step; } kMap[] = {
                {0x3C, 0x0001, 0x0008}, {0x40, 0x0002, 0x0008}, {0x48, 0x0010, 0x0040}, {0x4C, 0x0020, 0x0040},
                {0x54, 0x0200, 0x0800}, {0x58, 0x0400, 0x0800}, {0x5C, 0x1000, 0x2000}, {0x44, 0x0004, 0x0008}, {0x50, 0x0080, 0x0100},
            };
            uint16_t *out = reinterpret_cast<uint16_t *>(reinterpret_cast<uint32_t>(voice) + 0x14A);
            for (int k = 0; k < 9; ++k) {
                const uint16_t cur = S16(kMap[k].cur);
                *out++ = cur; if (cur != 0) mask |= kMap[k].bit_cur;
                const int16_t step = ramp_step(cur, S16(kMap[k].cur + 2));
                *out++ = static_cast<uint16_t>(step); if (step != 0) mask |= kMap[k].bit_step;
            }
            U16(reinterpret_cast<uint32_t>(voice) + 0x144) = static_cast<uint16_t>(mask);
            U32(reinterpret_cast<uint32_t>(voice) + 0x1C) |= 0x12;
        }
    }
    // move the global DSP-gain index one step per call towards the requested index and push it to the AI/DSP: r13-0x7508 current, r13-0x7504 target
    const int32_t target = static_cast<int32_t>(SD(-0x7504));
    int32_t cur = static_cast<int32_t>(SD(-0x7508));
    const uint8_t *tbl = reinterpret_cast<const uint8_t *>(0x80190000u - 0x1C30u + 0xB8C);
    if (target > cur) { SD(-0x7508) = ++cur; reinterpret_cast<void (*)(uint32_t)>(0x8009AE2Cu)(tbl[cur]); reinterpret_cast<void (*)(uint32_t)>(0x8009AE58u)(tbl[cur]); }
    else if (target < cur) { SD(-0x7508) = --cur; reinterpret_cast<void (*)(uint32_t)>(0x8009AE2Cu)(tbl[cur]); reinterpret_cast<void (*)(uint32_t)>(0x8009AE58u)(tbl[cur]); }
}

// slot setters (r3 = voice, r4 = value)
static inline uint8_t *slot_of(uint8_t *voice) { return reinterpret_cast<uint8_t *>(0x80243580u) + U32(reinterpret_cast<uint32_t>(voice) + 0x18) * 0x60; }
void func_800CEB08(uint8_t *voice, int32_t level) { uint8_t *s = slot_of(voice); *reinterpret_cast<int32_t *>(s + 8) = level;   *reinterpret_cast<uint32_t *>(s + 4) |= 0x10000000u; }
void func_800CEB30(uint8_t *voice, int32_t level) { uint8_t *s = slot_of(voice); *reinterpret_cast<int32_t *>(s + 0xC) = level;  *reinterpret_cast<uint32_t *>(s + 4) |= 0x40000000u; }
void func_800CEB58(uint8_t *voice, int32_t level) {
    if (SD(-0x7500) == 3) return;                                   // no aux B in dolby mode
    uint8_t *s = slot_of(voice); *reinterpret_cast<int32_t *>(s + 0x10) = level; *reinterpret_cast<uint32_t *>(s + 4) |= 0x40000000u;
}
}
