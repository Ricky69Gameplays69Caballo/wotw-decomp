// Dolphin dsp_task.c: __DSP_exec_task (0x800D1084), __DSP_boot_task (0x800D1224), __DSP_insert_task (0x800D13B0).
// Task: +0 state, +4 priority, +0xC iram mmem addr, +0x10 iram length, +0x14 iram addr, +0x18 dram mmem addr, +0x1C dram
// length, +0x20 dram addr, +0x24 dsp init vector, +0x26 dsp resume vector, +0x38 next, +0x3C prev.
#include <stdint.h>
extern "C" {

uint32_t func_800D0990(void);                 // DSPCheckMailFromDSP
uint32_t func_800D09A0(void);                 // DSPReadMailFromDSP
uint32_t func_800D0980(void);                 // DSPCheckMailToDSP
void func_800D09B8(uint32_t mail);            // DSPSendMailToDSP
void func_800D0C10(const char *fmt, ...);     // __DSP_debug_printf

#define W(p, off) (*(uint32_t *)((uint8_t *)(p) + (off)))
#define H(p, off) (*(uint16_t *)((uint8_t *)(p) + (off)))
#define P(p, off) (*(uint8_t **)((uint8_t *)(p) + (off)))
#define SDAP(off) (*(uint8_t **)(0x802613A0u - (off)))
#define CUR SDAP(0x74C0)
#define FIRST SDAP(0x74C4)
#define LAST SDAP(0x74C8)

static inline void send(uint32_t mail) {
    func_800D09B8(mail);
    while (func_800D0980()) {}
}

// tells the task kernel where to save the outgoing task's DRAM and what to load / start for the incoming one
void func_800D1084(uint8_t *curr, uint8_t *next) {
    if (curr) {
        send(W(curr, 0x18));
        send(W(curr, 0x1C));
        send(W(curr, 0x20));
    } else {
        send(0);
        send(0);
        send(0);
    }
    send(W(next, 0xC));
    send(W(next, 0x10));
    send(W(next, 0x14));
    if (W(next, 0) == 0) {
        send(H(next, 0x24));
        send(0);
        send(0);
        send(0);
    } else {
        send(H(next, 0x26));
        send(W(next, 0x18));
        send(W(next, 0x1C));
        send(W(next, 0x20));
    }
}

void func_800D1224(uint8_t *task) {
    const char *msg = (const char *)0x80190368u;
    volatile uint32_t mail;

    while (!func_800D0990()) {}
    mail = func_800D09A0();
    (void)mail;
    send(0x80F3A001u);
    send(W(task, 0xC));
    send(0x80F3C002u);
    send(W(task, 0x14) & 0xFFFF);
    send(0x80F3A002u);
    send(W(task, 0x10));
    send(0x80F3B002u);
    send(0);
    send(0x80F3D001u);
    send(H(task, 0x24));
    func_800D0C10(msg, task);
    func_800D0C10(msg + 0x20, W(task, 0xC));
    func_800D0C10(msg + 0x50, W(task, 0x14));
    func_800D0C10(msg + 0x80, W(task, 0x10));
    func_800D0C10(msg + 0xB0, W(task, 0x1C));
    func_800D0C10(msg + 0xE0, H(task, 0x24));
}

// links the task into the list ordered by priority (lower value first; equal priorities keep insertion order)
void func_800D13B0(uint8_t *task) {
    uint8_t *t;

    if (!FIRST) {
        CUR = task;
        LAST = task;
        FIRST = task;
        P(task, 0x3C) = 0;
        P(task, 0x38) = 0;
        return;
    }
    for (t = FIRST; t; t = P(t, 0x38)) {
        if (W(task, 4) < W(t, 4)) {
            P(task, 0x3C) = P(t, 0x3C);
            P(t, 0x3C) = task;
            P(task, 0x38) = t;
            if (!P(task, 0x3C)) FIRST = task;
            else P(P(task, 0x3C), 0x38) = task;
            break;
        }
    }
    if (!t) {
        P(LAST, 0x38) = task;
        P(task, 0x38) = 0;
        P(task, 0x3C) = LAST;
        LAST = task;
    }
}
}
