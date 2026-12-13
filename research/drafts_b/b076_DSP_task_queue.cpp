// UNVERIFIED draft. __DSP_exec_task (0x800D1084), __DSP_boot_task (0x800D1224), __DSP_insert_task (0x800D13B0).
// Task record as in b075_DSP_handler.cpp, plus: +4 priority, +0x0C iram_mmem_addr, +0x10 iram_length, +0x14 iram_addr, +0x18 dram_mmem_addr, +0x1C dram_length,
// +0x20 dram_addr, +0x24 dsp_init_vector, +0x26 dsp_resume_vector.
#include "H_common.h"
extern "C" {

#define SD(off) U32(0x802613A0u + (off))

static inline void mail(uint32_t m) { reinterpret_cast<void (*)(uint32_t)>(0x800D09B8u)(m); while (reinterpret_cast<uint32_t (*)(void)>(0x800D0980u)() != 0) {} }

struct DSPTaskQ { uint32_t state, priority, flags, iram_mmem, iram_len, iram_addr, dram_mmem, dram_len, dram_addr; };   // layout only for documentation

// prev = r3 (task being swapped out, may be null), task = r4 (task to start/resume)
void __DSP_exec_task(uint8_t *prev, uint8_t *task) {
    if (prev != nullptr) {                                                                // save area of the outgoing task: dram image + counters
        mail(U32(reinterpret_cast<uint32_t>(prev) + 0x18));
        mail(U32(reinterpret_cast<uint32_t>(prev) + 0x1C));
        mail(U32(reinterpret_cast<uint32_t>(prev) + 0x20));
    } else { mail(0); mail(0); mail(0); }
    mail(U32(reinterpret_cast<uint32_t>(task) + 0x0C));                                   // iram source / length / destination
    mail(U32(reinterpret_cast<uint32_t>(task) + 0x10));
    mail(U32(reinterpret_cast<uint32_t>(task) + 0x14));
    if (U32(reinterpret_cast<uint32_t>(task)) == 0) {                                     // first run: init vector, no dram restore
        mail(U16(reinterpret_cast<uint32_t>(task) + 0x24));
        mail(0); mail(0); mail(0);
    } else {                                                                              // resumed: resume vector + dram image of the task
        mail(U16(reinterpret_cast<uint32_t>(task) + 0x26));
        mail(U32(reinterpret_cast<uint32_t>(task) + 0x18));
        mail(U32(reinterpret_cast<uint32_t>(task) + 0x1C));
        mail(U32(reinterpret_cast<uint32_t>(task) + 0x20));
    }
}

void __DSP_boot_task(uint8_t *task) {
    while (reinterpret_cast<uint32_t (*)(void)>(0x800D0990u)() == 0) {}                   // wait for the DSP's boot-ready mail
    volatile uint32_t ready = reinterpret_cast<uint32_t (*)(void)>(0x800D09A0u)(); (void)ready;
    mail(0x80F3A001u);
    mail(U32(reinterpret_cast<uint32_t>(task) + 0x0C));
    mail(0x80F3C002u);
    mail(U32(reinterpret_cast<uint32_t>(task) + 0x14) & 0xFFFFu);
    mail(0x80F3A002u);
    mail(U32(reinterpret_cast<uint32_t>(task) + 0x10));
    mail(0x80F3B002u);
    mail(0);
    mail(0x80F3D001u);
    mail(U16(reinterpret_cast<uint32_t>(task) + 0x24));
    // debug prints (compiled out to __DSP_debug_printf with the strings at 0x80190368 + n*0x20..): task, iram_mmem, iram_addr, iram_length, dram_length, init vector
    const uint32_t S = 0x80190000u - 0x1C00u + 0x368u - 0x368u + 0x368u;
    (void)S;
    reinterpret_cast<void (*)(const char *, ...)>(0x800D0C10u)(reinterpret_cast<const char *>(0x80190368u), task);
    reinterpret_cast<void (*)(const char *, ...)>(0x800D0C10u)(reinterpret_cast<const char *>(0x80190388u), U32(reinterpret_cast<uint32_t>(task) + 0x0C));
    reinterpret_cast<void (*)(const char *, ...)>(0x800D0C10u)(reinterpret_cast<const char *>(0x801903B8u), U32(reinterpret_cast<uint32_t>(task) + 0x14));
    reinterpret_cast<void (*)(const char *, ...)>(0x800D0C10u)(reinterpret_cast<const char *>(0x801903E8u), U32(reinterpret_cast<uint32_t>(task) + 0x10));
    reinterpret_cast<void (*)(const char *, ...)>(0x800D0C10u)(reinterpret_cast<const char *>(0x80190418u), U32(reinterpret_cast<uint32_t>(task) + 0x1C));
    reinterpret_cast<void (*)(const char *, ...)>(0x800D0C10u)(reinterpret_cast<const char *>(0x80190448u), U16(reinterpret_cast<uint32_t>(task) + 0x24));
}

// priority-ordered doubly linked list (first = r13-0x74C4, last = r13-0x74C8, current = r13-0x74C0; lower priority value runs first)
void __DSP_insert_task(uint8_t *task) {
    uint32_t &first = SD(-0x74C4), &last = SD(-0x74C8), &curr = SD(-0x74C0);
    const uint32_t t = reinterpret_cast<uint32_t>(task);
    if (first == 0) {                                                                     // empty list
        curr = t; last = t; first = t;
        U32(t + 0x3C) = 0; U32(t + 0x38) = 0;
        return;
    }
    for (uint32_t n = first; n != 0; n = U32(n + 0x38)) {
        if (U32(t + 4) < U32(n + 4)) {                                                    // insert before n
            U32(t + 0x3C) = U32(n + 0x3C);
            U32(n + 0x3C) = t;
            U32(t + 0x38) = n;
            const uint32_t p = U32(t + 0x3C);
            if (p == 0) first = t; else U32(p + 0x38) = t;
            return;
        }
    }
    U32(last + 0x38) = t;                                                                 // append at the tail
    U32(t + 0x38) = 0;
    U32(t + 0x3C) = last;
    last = t;
}
}
