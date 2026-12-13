// UNVERIFIED draft. __DSP_debug_printf (0x800D0C10) and __DSPHandler (0x800D0C60, interrupt handler of the DSP mailbox).
// Task record: +0 state (1 run, 2 yield, 3 done), +8 flags (bit 0x2 = priority-inversion-ok), +0x28 init_cb, +0x2C resume_cb, +0x30 done_cb, +0x34 request_cb, +0x38 next, +0x3C prev.
// Globals (r13-relative): -0x74C0 current task, -0x74C4 first task, -0x74C8 last task, -0x74D0 pending ("rude") task, -0x74D4 rude-pending flag.
#include "H_common.h"
extern "C" {

#define SD(off) U32(0x802613A0u + (off))

struct DSPTask {
    uint32_t state;           // +0x00
    uint32_t pad04;
    uint32_t flags;           // +0x08
    uint8_t  pad0c[0x1C];
    void   (*init_cb)(DSPTask *);     // +0x28
    void   (*resume_cb)(DSPTask *);   // +0x2C
    void   (*done_cb)(DSPTask *);     // +0x30
    void   (*request_cb)(DSPTask *);  // +0x34
    DSPTask *next;                    // +0x38
    DSPTask *prev;                    // +0x3C
};

void __DSP_debug_printf(const char *fmt, ...) { (void)fmt; }                  // compiled-out debug print (only spills the varargs)

enum { MAIL_INIT = 0xDCD10000u, MAIL_RESUME = 0xDCD10001u, MAIL_YIELD = 0xDCD10002u, MAIL_DONE = 0xDCD10003u, MAIL_NEW = 0xDCD10004u };

static inline void send(uint32_t m) { reinterpret_cast<void (*)(uint32_t)>(0x800D09B8u)(m); while (reinterpret_cast<uint32_t (*)(void)>(0x800D0980u)() != 0) {} }
static inline void exec_task(DSPTask *prev, DSPTask *task) { reinterpret_cast<void (*)(DSPTask *, DSPTask *)>(0x800D1084u)(prev, task); }
static inline void update_rom(DSPTask *t) { reinterpret_cast<void (*)(DSPTask *)>(0x800D1450u)(t); }

void __DSPHandler(int16_t exception, void *context) {
    uint8_t *const dsp = reinterpret_cast<uint8_t *>(0xCC005000u);
    U16(0xCC00500Au) = static_cast<uint16_t>((U16(0xCC00500Au) & ~0x28u) | 0x80u);        // acknowledge the DSP interrupt (clear AI/AR, keep DSP-int bit)
    (void)dsp;
    uint8_t ctx[0x2C8];
    reinterpret_cast<void (*)(void *)>(0x8008A560u)(ctx);                                  // OSClearContext(&tmp)
    reinterpret_cast<void (*)(void *)>(0x8008A398u)(ctx);                                  // OSSetCurrentContext(&tmp)
    while (reinterpret_cast<uint32_t (*)(void)>(0x800D0990u)() == 0) {}                    // wait for mail from DSP
    uint32_t mail = reinterpret_cast<uint32_t (*)(void)>(0x800D09A0u)();
    DSPTask *cur = reinterpret_cast<DSPTask *>(SD(-0x74C0));
    if ((cur->flags & 2) && mail == MAIL_YIELD) mail = MAIL_DONE;                          // tasks with the "no yield" flag are treated as finished
    switch (mail) {
    case MAIL_INIT:
        cur->state = 1;
        if (cur->init_cb) cur->init_cb(cur);
        break;
    case MAIL_RESUME:
        cur->state = 1;
        if (cur->resume_cb) cur->resume_cb(cur);
        break;
    case MAIL_YIELD:
        if (SD(-0x74D4) != 0) {                                                            // a "rude" (immediate) task is waiting
            if (cur == reinterpret_cast<DSPTask *>(SD(-0x74D0))) {
                send(0xCDD10003u);                                                         // tell the DSP to finish
                SD(-0x74D0) = 0; SD(-0x74D4) = 0;
                if (reinterpret_cast<DSPTask *>(SD(-0x74C0))->resume_cb) reinterpret_cast<DSPTask *>(SD(-0x74C0))->resume_cb(reinterpret_cast<DSPTask *>(SD(-0x74C0)));
            } else {
                send(0xCDD10001u);                                                         // swap to the rude task
                exec_task(reinterpret_cast<DSPTask *>(SD(-0x74C0)), reinterpret_cast<DSPTask *>(SD(-0x74D0)));
                DSPTask *old = reinterpret_cast<DSPTask *>(SD(-0x74C0));
                old->state = 2;
                SD(-0x74D4) = 0;
                SD(-0x74C0) = SD(-0x74D0);
                SD(-0x74D0) = 0;
            }
        } else if (cur->next == nullptr) {                                                 // no successor: this is the last task
            if (cur == reinterpret_cast<DSPTask *>(SD(-0x74C4))) {                        // only task: just resume it
                send(0xCDD10003u);
                if (reinterpret_cast<DSPTask *>(SD(-0x74C0))->resume_cb) reinterpret_cast<DSPTask *>(SD(-0x74C0))->resume_cb(reinterpret_cast<DSPTask *>(SD(-0x74C0)));
            } else {                                                                       // go to the first task
                send(0xCDD10001u);
                exec_task(reinterpret_cast<DSPTask *>(SD(-0x74C0)), reinterpret_cast<DSPTask *>(SD(-0x74C4)));
                reinterpret_cast<DSPTask *>(SD(-0x74C0))->state = 2;
                SD(-0x74C0) = SD(-0x74C4);
            }
        } else {                                                                           // go to the next task in the ring
            send(0xCDD10001u);
            exec_task(reinterpret_cast<DSPTask *>(SD(-0x74C0)), cur->next);
            reinterpret_cast<DSPTask *>(SD(-0x74C0))->state = 2;
            SD(-0x74C0) = reinterpret_cast<uint32_t>(reinterpret_cast<DSPTask *>(SD(-0x74C0))->next);
        }
        break;
    case MAIL_DONE:
        if (SD(-0x74D4) != 0) {
            if (cur->done_cb) cur->done_cb(cur);
            send(0xCDD10001u);
            exec_task(nullptr, reinterpret_cast<DSPTask *>(SD(-0x74D0)));
            update_rom(reinterpret_cast<DSPTask *>(SD(-0x74C0)));                          // unlink the finished task
            SD(-0x74D4) = 0;
            SD(-0x74C0) = SD(-0x74D0);
            SD(-0x74D0) = 0;
        } else if (cur->next == nullptr) {
            if (cur == reinterpret_cast<DSPTask *>(SD(-0x74C4))) {                         // last remaining task finished
                if (cur->done_cb) cur->done_cb(cur);
                send(0xCDD10002u);
                reinterpret_cast<DSPTask *>(SD(-0x74C0))->state = 3;
                update_rom(reinterpret_cast<DSPTask *>(SD(-0x74C0)));
            } else {                                                                        // finished the tail: continue at the head
                if (cur->done_cb) cur->done_cb(cur);
                send(0xCDD10001u);
                reinterpret_cast<DSPTask *>(SD(-0x74C0))->state = 3;
                exec_task(nullptr, reinterpret_cast<DSPTask *>(SD(-0x74C4)));
                SD(-0x74C0) = SD(-0x74C4);
                update_rom(reinterpret_cast<DSPTask *>(SD(-0x74C8)));
            }
        } else {                                                                            // finished a middle task: continue at its successor
            if (cur->done_cb) cur->done_cb(cur);
            send(0xCDD10001u);
            reinterpret_cast<DSPTask *>(SD(-0x74C0))->state = 3;
            exec_task(nullptr, reinterpret_cast<DSPTask *>(SD(-0x74C0))->next);
            SD(-0x74C0) = reinterpret_cast<uint32_t>(reinterpret_cast<DSPTask *>(SD(-0x74C0))->next);
            update_rom(reinterpret_cast<DSPTask *>(SD(-0x74C0))->prev);
        }
        break;
    case MAIL_NEW:
        if (cur->request_cb) cur->request_cb(cur);
        break;
    default:
        break;
    }
    reinterpret_cast<void (*)(void *)>(0x8008A560u)(ctx);
    reinterpret_cast<void (*)(void *)>(0x8008A398u)(context);                              // restore the interrupted context
}
}
