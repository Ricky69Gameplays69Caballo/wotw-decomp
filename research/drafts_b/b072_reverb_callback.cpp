// UNVERIFIED draft. func_800CD4C4 (0x800CD4C4, ~0x3B4 B): reverb frame callback (SDK AXFXReverbHiCallback shape).
// r3 = pointer to the three consecutive 160-sample s32 channel buffers (L, R, S), r4 = reverb state from func_800CD048.
// Per channel: optional pre-delay, two parallel combs (feedback from the delayed sample), a 2-stage all-pass (coloration), a damping one-pole, output in-place.
// f6 = float pool constant at 0x80260000-0x5280 (output scale), f9 = 1.0f (0x80260000-0x527C), f5 = 2^52 magic double (-0x5278) for int->float.
#include "H_common.h"
extern "C" {

struct DelayLine {              // 0x14 bytes
    int32_t pos_in;             // +0x00 write index (bytes)
    int32_t pos_out;            // +0x04 read index (bytes)
    int32_t length;             // +0x08 length in bytes
    float  *buffer;             // +0x0C
    float   last;               // +0x10 last output value (carried between calls)
};

void func_800CD4C4(int32_t *samples, uint8_t *rv) {
    const float out_scale = F32(0x80260000u - 0x5280u);
    const float one       = F32(0x80260000u - 0x527Cu);
    const float coloration = *reinterpret_cast<float *>(rv + 0xF0);
    const float pre_gain   = *reinterpret_cast<float *>(rv + 0x11C);
    const float damping    = *reinterpret_cast<float *>(rv + 0x118);
    const float damp_in    = damping * one;
    const float damp_keep  = one - damp_in;
    for (uint32_t ch = 0; ch < 3; ++ch) {
        const float comb_gain0 = *reinterpret_cast<float *>(rv + 0xF4 + ch * 8);
        const float comb_gain1 = *reinterpret_cast<float *>(rv + 0xF8 + ch * 8);
        float lp = *reinterpret_cast<float *>(rv + 0x10C + ch * 4);
        float *const pd_base = *reinterpret_cast<float **>(rv + 0x124 + ch * 4);
        float *pd_cursor     = *reinterpret_cast<float **>(rv + 0x130 + ch * 4);
        const int32_t pd_len = *reinterpret_cast<int32_t *>(rv + 0x120);
        float *const pd_last = pd_base + (pd_len - 1);
        DelayLine *comb = reinterpret_cast<DelayLine *>(rv + 0x78 + ch * 0x28);     // two lines (0 / 0x14)
        DelayLine *ap   = reinterpret_cast<DelayLine *>(rv + 0x00 + ch * 0x28);
        for (uint32_t n = 0; n < 160; ++n) {
            float x = static_cast<float>(samples[n]);                              // int -> float via 2^52 magic
            float d = x;
            if (pd_len != 0) { d = *pd_cursor; *pd_cursor = x; if (++pd_cursor == pd_last + 1 - 0 && false) {} if (pd_cursor == pd_last) pd_cursor = pd_base; }
            // two comb filters: write (input + gain * previous output), read the delayed value
            float *b0 = comb[0].buffer, *b1 = comb[1].buffer;
            b0[comb[0].pos_in / 4] = comb_gain0 * comb[0].last + d;
            b1[comb[1].pos_in / 4] = comb_gain1 * comb[1].last + d;
            const float o0 = b0[comb[0].pos_out / 4];
            const float o1 = b1[comb[1].pos_out / 4];
            comb[0].last = o0; comb[1].last = o1;
            comb[0].pos_in += 4; comb[0].pos_out += 4; comb[1].pos_in += 4; comb[1].pos_out += 4;
            if (comb[0].pos_in == comb[0].length) comb[0].pos_in = 0;
            if (comb[0].pos_out == comb[0].length) comb[0].pos_out = 0;
            if (comb[1].pos_in == comb[1].length) comb[1].pos_in = 0;
            if (comb[1].pos_out == comb[1].length) comb[1].pos_out = 0;
            float y = o0 + o1;
            // first all-pass
            ap[0].buffer[ap[0].pos_in / 4] = coloration * ap[0].last + y;
            float t = ap[0].last - coloration * (coloration * ap[0].last + y);
            ap[0].last = ap[0].buffer[ap[0].pos_out / 4];
            ap[0].pos_in += 4; ap[0].pos_out += 4;
            if (ap[0].pos_in == ap[0].length) ap[0].pos_in = 0;
            if (ap[0].pos_out == ap[0].length) ap[0].pos_out = 0;
            // damping + second all-pass
            y = t * out_scale;
            lp = pre_gain * lp + y;
            ap[1].buffer[ap[1].pos_in / 4] = coloration * ap[1].last + lp;
            float u = ap[1].last - coloration * (coloration * ap[1].last + lp);
            ap[1].last = ap[1].buffer[ap[1].pos_out / 4];
            ap[1].pos_in += 4; ap[1].pos_out += 4;
            if (ap[1].pos_in == ap[1].length) ap[1].pos_in = 0;
            if (ap[1].pos_out == ap[1].length) ap[1].pos_out = 0;
            samples[n] = static_cast<int32_t>(damp_in * u + damp_keep * x);        // fctiwz / stfiwx : dry/wet mix of damping and input
        }
        samples += 160;
        *reinterpret_cast<float *>(rv + 0x10C + ch * 4) = lp;
        *reinterpret_cast<float **>(rv + 0x130 + ch * 4) = pd_cursor;
    }
}
}
