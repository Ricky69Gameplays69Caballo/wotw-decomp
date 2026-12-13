// UNVERIFIED draft. func_800CD048 (0x800CD048, ~0x47C B): reverb unit initialisation (SDK AXFXReverbHiInit-style, 3 channels x 2 comb + 2 all-pass delay lines).
// Arguments: r3 = reverb state (0x13C bytes), f1..f5 = coloration, time, damping, pre-delay, crosstalk.
// Constants come from the r13-relative float pool: -0x6648 = 0.0f, -0x6644 = 1.0f, -0x6640 = 0.01f, -0x663c = 10.0f (time upper bound, also 1 s base),
// -0x6638 = 0.1f (pre-delay maximum), -0x6634 = 32000.0f (sample rate), -0x6630/-0x662c = crosstalk scaling constants, -0x6628 = 2^52 magic (int->float).
// Returns 1 on success, 0 on bad parameter or allocation failure (everything allocated so far is released through func_800CD878).
#include "H_common.h"
extern "C" {

static const uint32_t kDelayLens = 0x80190000u - 0x1C40u;       // lis(-0x7fe7) - 0x1C40 : table of delay lengths (comb 6 + all-pass 6 entries)

// allocation hook: function pointer stored at r13-0x7B08 (AXFX allocator)
static inline void *fx_alloc(uint32_t bytes) { return reinterpret_cast<void *(*)(uint32_t)>(U32(0x802613A0u - 0x7B08u))(bytes); }

// state layout (offsets): per channel c (0..2) the comb lines at +c*0x28 (two lines of 0x14 bytes each: +0 index, +4 pos, +8 len(words), +0xC buf, +0x10 gain),
// all-pass lines at +0x78 + c*0x28 ...; +0xF0 coloration, +0xF4 comb gains[6], +0x10C/+0x110/+0x114 per-channel gains, +0x118 damping,
// +0x11C pre-delay gain, +0x120 pre-delay length, +0x124 pre-delay buffers[3], +0x130 pre-delay cursors[3].
uint32_t func_800CD048(uint8_t *rv, float coloration, float time, float damping, float pre_delay, float crosstalk) {
    const float zero = F32(0x0u) * 0.0f, one = 1.0f;                                   // pool constants 0.0f / 1.0f
    (void)zero;
    if (time < 0.01f || time > 10.0f || coloration < 0.0f || coloration > 1.0f ||
        damping < 0.0f || damping > 1.0f || crosstalk < 0.0f || crosstalk > 1.0f ||
        pre_delay < 0.0f || pre_delay > 0.1f)
        return 0;
    reinterpret_cast<void (*)(void *, int, uint32_t)>(0x80082874u)(rv, 0, 0x13C);          // memset(rv, 0, 0x13C)
    const float rate = 32000.0f;
    float lines_scale = rate * time;                                                   // f28 = rate * time
    for (uint32_t ch = 0; ch < 3; ++ch) {
        const uint32_t *lens = reinterpret_cast<const uint32_t *>(kDelayLens);
        for (uint32_t k = 0; k < 2; ++k) {                                             // comb lines
            uint8_t *line = rv + (ch * 2 + k) * 0x14;
            const uint32_t len = lens[k] + 2;
            *reinterpret_cast<uint32_t *>(line + 0x80) = len * 4;
            void *buf = fx_alloc(len * 4);
            *reinterpret_cast<void **>(line + 0x84) = buf;
            if (buf == nullptr) { reinterpret_cast<void (*)(void *)>(0x800CD878u)(rv); return 0; }
            reinterpret_cast<void (*)(void *, int, uint32_t)>(0x80082874u)(buf, 0, len * 4);
            *reinterpret_cast<float *>(line + 0x88) = 0.0f;
            int32_t pos = *reinterpret_cast<int32_t *>(line + 0x78) - static_cast<int32_t>(lens[k]) * 4;
            while (pos < 0) pos += *reinterpret_cast<int32_t *>(line + 0x80);
            *reinterpret_cast<int32_t *>(line + 0x7C) = pos;
            *reinterpret_cast<float *>(rv + 0xF4 + (ch * 2 + k) * 4) =                 // feedback gain = pow(10, -3 * len / (rate*time)) via func_800D1554
                reinterpret_cast<float (*)(float, float)>(0x800D1554u)(10.0f, static_cast<float>(-3 * static_cast<int32_t>(lens[k])) / lines_scale);
        }
        for (uint32_t k = 0; k < 2; ++k) {                                             // all-pass lines (same pattern, record base +0)
            uint8_t *line = rv + (ch * 2 + k) * 0x14;
            const uint32_t len = lens[6 + k] + 2;
            *reinterpret_cast<uint32_t *>(line + 8) = len * 4;
            void *buf = fx_alloc(len * 4);
            *reinterpret_cast<void **>(line + 0xC) = buf;
            if (buf == nullptr) { reinterpret_cast<void (*)(void *)>(0x800CD878u)(rv); return 0; }
            reinterpret_cast<void (*)(void *, int, uint32_t)>(0x80082874u)(buf, 0, len * 4);
            *reinterpret_cast<float *>(line + 0x10) = 0.0f;
            int32_t pos = *reinterpret_cast<int32_t *>(line + 0) - static_cast<int32_t>(lens[6 + k]) * 4;
            *reinterpret_cast<int32_t *>(line + 4) = pos;
            while (*reinterpret_cast<int32_t *>(line + 4) < 0) *reinterpret_cast<int32_t *>(line + 4) += *reinterpret_cast<int32_t *>(line + 8);
        }
        *reinterpret_cast<float *>(rv + 0x10C + ch * 4) = 0.0f;                        // low-pass state
    }
    *reinterpret_cast<float *>(rv + 0xF0) = coloration;
    *reinterpret_cast<float *>(rv + 0x118) = damping;
    float gain = crosstalk;
    *reinterpret_cast<float *>(rv + 0x11C) = gain;
    if (gain < 0.0f) gain = 0.0f;                                                      // clamp (constant at -0x6630)
    *reinterpret_cast<float *>(rv + 0x11C) = one - (0.0f + gain);                      // 1 - (c0 + k*gain), constants at -0x6630/-0x662c
    if (pre_delay != 0.0f) {                                                           // pre-delay lines (3 channels)
        *reinterpret_cast<int32_t *>(rv + 0x120) = static_cast<int32_t>(rate * pre_delay);
        for (uint32_t ch = 0; ch < 3; ++ch) {
            void *buf = fx_alloc(*reinterpret_cast<uint32_t *>(rv + 0x120) * 4);
            *reinterpret_cast<void **>(rv + 0x124 + ch * 4) = buf;
            if (buf == nullptr) { reinterpret_cast<void (*)(void *)>(0x800CD878u)(rv); return 0; }
            reinterpret_cast<void (*)(void *, int, uint32_t)>(0x80082874u)(buf, 0, *reinterpret_cast<uint32_t *>(rv + 0x120) * 4);
            *reinterpret_cast<void **>(rv + 0x130 + ch * 4) = buf;
        }
    } else {
        *reinterpret_cast<uint32_t *>(rv + 0x120) = 0;
        for (uint32_t ch = 0; ch < 3; ++ch) { *reinterpret_cast<uint32_t *>(rv + 0x124 + ch * 4) = 0; *reinterpret_cast<uint32_t *>(rv + 0x130 + ch * 4) = 0; }
    }
    return 1;
}
}
