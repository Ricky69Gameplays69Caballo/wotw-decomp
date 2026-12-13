// UNVERIFIED draft. Sound-event instance update chain:  func_800BE548 (0x800BE548, 752 B: per-frame instance driver) and
// func_800BE838 (0x800BE838, 624 B: modulation-envelope evaluation).  Instance fields as listed in b055.
#include "H_common.h"
extern "C" {

#define STEP U32(0x802613A0u - 0x7630u)        // r13-0x7630 : time step of the current update (ticks)
#define INITIALISED U32(0x802613A0u - 0x7634u) // r13-0x7634 : set to 1 on first use

// ---- func_800BE548(instance = r3, step = r4) : returns 1 when the instance is finished and must be released, 0 otherwise
//   +0x80 stopped flag   +0x84 fade length (-1 none)   +0x88 fade position   +0x8C fade factor (0..1)   +0x90 fading-in flag (0 = fading out)
//   +0x74 stop-timer length (-1 none)   +0x78 stop-timer remaining   +0x7C stop factor
int func_800BE548(uint32_t inst, int32_t step) {
    if (inst == 0) { reinterpret_cast<void (*)(const char *)>(0x800BF4C4u)(reinterpret_cast<const char *>(0x80097000u - 0x7624u)); return 0; }   // NULL instance: log
    if (INITIALISED == 0) INITIALISED = 1;
    STEP = static_cast<uint32_t>(step);
    int32_t fade_length = S32(inst + 0x84);
    if (fade_length != -1) {                                                 // a fade is running
        uint32_t position = U32(inst + 0x88);
        if (U32(inst + 0x90) == 0) {                                         // fading OUT: release the voices when the fade just started (position unset)
            if (position == 0) {
                for (uint8_t v = 0; v < U32(inst + 0x6C); ++v)
                    reinterpret_cast<void (*)(uint32_t)>(0x800C3EE4u)(U32(inst + 0x2C + 4u * v));      // stop voice v
                U32(inst + 0x84) = 0xFFFFFFFFu;
                U32(inst + 0x80) = 1;                                        // stopped
                return 0;
            }
        } else if (position == 0) {                                          // fading IN from silence: (re)start the voices
            for (uint8_t v = 0; v < U32(inst + 0x6C); ++v)
                reinterpret_cast<void (*)(uint32_t)>(0x800C40A0u)(U32(inst + 0x2C + 4u * v));          // resume voice v
            U32(inst + 0x80) = 0;
        }
        position = U32(inst + 0x88);
        if (U32(inst + 0x90) != 0) { int32_t p = static_cast<int32_t>(position) - step; if (p < 0) p = 0; U32(inst + 0x88) = static_cast<uint32_t>(p); }   // counting down to 0
        else                       { int32_t p = static_cast<int32_t>(position) + step; if (p > fade_length) p = fade_length; U32(inst + 0x88) = static_cast<uint32_t>(p); }   // counting up to length
        if (fade_length != 0) F32(inst + 0x8C) = static_cast<float>(S32(inst + 0x88)) / static_cast<float>(fade_length);   // linear fade factor
        else                  F32(inst + 0x8C) = *reinterpret_cast<volatile float *>(0x80097000u - 0x75F0u);                 // 1.0
        reinterpret_cast<void (*)(uint32_t)>(0x800BEAA8u)(inst);             // push the new gain to the voices
        if (U32(inst + 0x90) == 0 && U32(inst + 0x88) == U32(inst + 0x84)) U32(inst + 0x84) = 0xFFFFFFFFu;   // fade-out completed
    }
    if (U32(inst + 0x80) != 0) return 0;                                     // stopped
    if (S32(inst + 0x74) != -1) {                                            // stop timer running
        if (U32(inst + 0x78) == 0) {                                         // expired: stop all layer voices (count = min(desc+0x97, 16))
            uint32_t layers = U8(U32(inst + 8) + 0x97); if (layers > 0xF) layers = 0x10;
            for (uint8_t v = 0; v < layers; ++v) reinterpret_cast<void (*)(uint32_t)>(0x800C42A0u)(U32(inst + 0x2C + 4u * v));
            return 1;
        }
        int32_t remaining = static_cast<int32_t>(U32(inst + 0x78)) - step;
        U32(inst + 0x78) = remaining < 0 ? 0u : static_cast<uint32_t>(remaining);
        F32(inst + 0x7C) = static_cast<float>(S32(inst + 0x78)) / static_cast<float>(S32(inst + 0x74));
        reinterpret_cast<void (*)(uint32_t)>(0x800BEAA8u)(inst);
    }
    if (reinterpret_cast<int (*)(uint32_t)>(0x800BD8D0u)(inst) != 0) {        // process queued events; nonzero -> instance has more work: refresh envelopes
        // fallthrough to func_800BE838 below
    } else return 1;
    reinterpret_cast<void (*)(uint32_t)>(0x800BE838u)(inst);
    return 0;
}

// ---- func_800BE838(instance = r3): evaluates the descriptor's envelope tracks at the instance's local time (+0x20) and applies them
//   Track table (12 bytes each, count = desc+0x98): +0 key array (8-byte keys {time, value pair}), +4 target (0 gain, 1 pitch, 2 pan X, 3 pan Y), +8 key count (u16).
void func_800BE838(uint32_t inst) {
    const uint32_t desc = U32(inst + 8);
    float pan_x = *reinterpret_cast<volatile float *>(0x80097000u - 0x75ECu), pan_y = pan_x;
    bool pan_dirty = false;
    for (uint32_t t = 0; t < U8(desc + 0x98); ++t) {
        const uint32_t track = desc + t * 12;
        const uint16_t keys = U16(track + 8);
        if (keys <= 1) continue;
        const uint32_t key_base = U32(track);
        const uint32_t loop_length = U32(key_base + keys * 8 - 8);             // time of the last key
        uint32_t local = loop_length ? U32(inst + 0x20) % loop_length : 0;    // wrapped time
        uint32_t k = 0; while (local >= U32(key_base + 8 * (k + 1))) ++k;     // find the segment
        const uint32_t t0 = U32(key_base + 8 * k), t1 = U32(key_base + 8 * (k + 1));
        const float frac = static_cast<float>(local - t0) / static_cast<float>(t1 - t0);
        const float value = (1.0f - frac) * F32(key_base + 8 * k + 4) + frac * F32(key_base + 8 * (k + 1) + 4);
        for (uint32_t v = 0; v < U32(inst + 0x6C); ++v) {
            const uint32_t voice = U32(inst + 0x2C + 4 * v);
            switch (U32(track + 4)) {
            case 0: reinterpret_cast<void (*)(uint32_t, float)>(0x800C5590u)(voice, value); break;                                       // gain
            case 1: reinterpret_cast<void (*)(uint32_t, float)>(0x800C5634u)(voice, F32(inst + 0x11C) * (value + 1.0f)); break;           // pitch
            case 2: pan_x = value; pan_dirty = true; break;                                                                               // pan X (also stored in the global at r13-... -0x623C)
            case 3: pan_y = value; pan_dirty = true; break;
            }
            if (pan_dirty) { reinterpret_cast<void (*)(uint32_t, float, float)>(0x800C5870u)(voice, pan_x, pan_y); pan_dirty = false; }
        }
    }
    U32(inst + 0x20) += STEP;                                                // advance the instance clock
}
}
