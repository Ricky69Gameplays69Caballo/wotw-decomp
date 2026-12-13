// UNVERIFIED draft. func_800CC59C (0x800CC59C, 632 B): per-frame voice synchronisation (AXSyncVoices-style).
// Walks the 31 priority lists (31 down to 1, via func_800CA0C0(p) = list head) and publishes each voice's dirty parameters to the DSP block table
// 0x80231D80 (0xF4 bytes per block); estimates the DSP cycle cost per voice and falls back to the "stop" path if the budget at r13-0x7528 is exceeded.
// Then the priority-0 list (voices being released) is cleared out of the DSP blocks. Finally both block tables are flushed.
// func_800CC59C(arg = r3): arg is added to func_800CAA44() << 16 to form the starting cost accumulator base (minus 0x55F0).
#include "H_common.h"
extern "C" {

#define SD(off) U32(0x802613A0u + (off))

struct VoiceRec {                       // same record as in b062_AX_voice_alloc.cpp; only fields used here
    VoiceRec *next;                     // +0x00
    uint8_t   pad04[0x14];
    uint32_t  index;                    // +0x18 DSP block index
    uint32_t  dirty;                    // +0x1C
    uint32_t  ramp_pending;             // +0x20
    uint32_t  data_ptr;                 // +0x24
    uint32_t  data_words;               // +0x28
    uint8_t   pad2c[4];
    uint32_t  data_cursor;              // +0x30
    uint8_t   pad34[0x10C];
    uint16_t  pb_mode;                  // +0x140
    uint16_t  rate_idx;                 // +0x144 packed lookup indices
    uint16_t  state;                    // +0x146 (1 = playing)
    uint8_t   pad148[0x96];
    uint16_t  src_type;                 // +0x1DE
    uint8_t   pad1e0[0x12];
    uint16_t  aux_enable;               // +0x1F2
};

void func_800CC59C(uint32_t arg) {
    uint8_t *const blocks = reinterpret_cast<uint8_t *>(0x80231D80u);
    const uint32_t *const cost_table = reinterpret_cast<const uint32_t *>(0x80190000u - 0x5628u);  // lis(-0x7fe7) - 0x5628 : cost lookup
    SD(-0x7520) = 0;
    reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x80089CF4u)(0x80231D80u, 0x3D00);            // DCInvalidateRange(block table)
    reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x80089CF4u)(0x80231D80u + 0x3D00, 0x1000);
    uint32_t cost = (reinterpret_cast<uint32_t (*)(void)>(0x800CAA44u)() << 16) + arg - 0x55F0u;
    for (int prio = 0x1F; prio != 0; --prio) {
        for (VoiceRec *v = reinterpret_cast<VoiceRec *(*)(uint32_t)>(0x800CA0C0u)(prio); v != nullptr; v = v->next) {
            if (v->ramp_pending != 0) reinterpret_cast<void (*)(void *)>(0x800CBDB4u)(blocks + v->index * 0xF4);
            if (v->state == 1 || v->data_words != 0) {
                if (v->pb_mode != 2) cost += cost_table[v->src_type];
                if (v->aux_enable != 0) cost += 0x22B;
                const uint32_t r = v->rate_idx;
                cost += cost_table[0x54 / 4 + ((r >> 7) & 0x1C) / 4] + cost_table[0x54 / 4 + ((r >> 2) & 0x1C) / 4]   // per-stage costs
                      + 0x8C + cost_table[0x14 / 4 + ((r << 2) & 0x3C) / 4];
                if (SD(-0x7528) > cost) {
                    reinterpret_cast<void (*)(VoiceRec *)>(0x800CBE50u)(v);                      // within budget: publish
                } else {                                                                         // over budget: stop the voice
                    uint8_t *pb = blocks + v->index * 0xF4;
                    if (*reinterpret_cast<uint16_t *>(pb + 0xE) == 1) reinterpret_cast<void (*)(void *)>(0x800CBDB4u)(pb);
                    *reinterpret_cast<uint16_t *>(pb + 0x4C) = 0; *reinterpret_cast<uint16_t *>(pb + 0x4A) = 0;
                    *reinterpret_cast<uint16_t *>(pb + 0x48) = 0; *reinterpret_cast<uint16_t *>(pb + 0x46) = 0;
                    *reinterpret_cast<uint16_t *>(pb + 0x44) = 0; *reinterpret_cast<uint16_t *>(pb + 0x0E) = 0;
                    v->state = 0;
                    reinterpret_cast<void (*)(VoiceRec *)>(0x800CA2D4u)(v);                      // free the voice
                }
            } else {
                reinterpret_cast<void (*)(VoiceRec *)>(0x800CBE50u)(v);
            }
            v->dirty = 0; v->ramp_pending = 0; v->data_words = 0; v->data_ptr = 0; v->data_cursor = reinterpret_cast<uint32_t>(v) + 0x34;
        }
    }
    SD(-0x7524) = cost;                                                                          // final cost estimate
    for (VoiceRec *v = reinterpret_cast<VoiceRec *(*)(uint32_t)>(0x800CA0C0u)(0); v != nullptr; v = v->next) {   // priority 0: released voices
        if (v->ramp_pending != 0) reinterpret_cast<void (*)(void *)>(0x800CBDB4u)(blocks + v->index * 0xF4);
        v->ramp_pending = 0;
        uint8_t *pb = blocks + v->index * 0xF4;
        *reinterpret_cast<uint16_t *>(pb + 0x4C) = 0; *reinterpret_cast<uint16_t *>(pb + 0x4A) = 0;
        *reinterpret_cast<uint16_t *>(pb + 0x48) = 0; *reinterpret_cast<uint16_t *>(pb + 0x46) = 0;
        *reinterpret_cast<uint16_t *>(pb + 0x44) = 0; *reinterpret_cast<uint16_t *>(pb + 0x0E) = 0;
    }
    reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x80089D20u)(0x80231D80u, 0x3D00);            // DCFlushRange
    reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x80089D20u)(0x80231D80u + 0x3D00, 0x1000);
    reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x80089D20u)(0x80231D80u + 0x4D00, 0x4000);
}
}
