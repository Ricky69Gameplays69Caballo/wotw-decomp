// Dolphin OS OSThread.c: OSCreateThread (0x8008D540).
#include <stdint.h>
extern "C" {

struct OSThread;
struct OSThreadView {
    uint8_t context[0x2C8];
    uint16_t state;                 // +0x2C8
    uint16_t attr;                  // +0x2CA
    int32_t suspend;                // +0x2CC
    int32_t priority;               // +0x2D0
    int32_t base;                   // +0x2D4
    void *val;                      // +0x2D8
    void *queue;                    // +0x2DC
    void *linkNext, *linkPrev;      // +0x2E0 / +0x2E4
    OSThreadView *queueJoinHead, *queueJoinTail;   // +0x2E8 / +0x2EC
    void *mutex;                    // +0x2F0
    void *queueMutexHead, *queueMutexTail;         // +0x2F4 / +0x2F8
    OSThreadView *activeNext, *activePrev;         // +0x2FC / +0x300
    uint8_t *stackBase;             // +0x304
    uint32_t *stackEnd;             // +0x308
    int32_t error;                  // +0x30C
    void *specific[2];              // +0x310 / +0x314
};

void func_8008A584(OSThreadView *thread, void *func, void *sp);   // OSInitContext
int func_8008B060(void);                                          // OSDisableInterrupts
int func_8008B088(int);                                           // OSRestoreInterrupts
void func_8008D728(void);                                         // OSExitThread

#define OSErrorTable ((void **)0x801ED650u)
#define __OSActiveThreadQueueHead (*reinterpret_cast<OSThreadView **>(0x800000DCu))
#define __OSActiveThreadQueueTail (*reinterpret_cast<OSThreadView **>(0x800000E0u))
#define __OSFpscrEnableBits (*reinterpret_cast<uint32_t *>(0x802613A0u - 0x7EB0u))

static inline uint32_t &W(void *base, uint32_t off) { return *reinterpret_cast<uint32_t *>(reinterpret_cast<uint8_t *>(base) + off); }

int OSCreateThread(OSThreadView *thread, void *func, void *param, void *stack, uint32_t stackSize, int32_t priority, uint16_t attr) {
    int enabled;
    uint32_t sp;
    int i;

    if (priority < 0 || priority > 31) return 0;
    thread->state = 1;
    thread->attr = attr & 1;
    thread->base = priority;
    thread->priority = priority;
    thread->suspend = 1;
    thread->val = (void *)-1;
    thread->mutex = 0;
    thread->queueJoinTail = 0;
    thread->queueJoinHead = 0;
    thread->queueMutexTail = 0;
    thread->queueMutexHead = 0;
    sp = (uint32_t)stack & ~7u;
    ((uint32_t *)sp)[-2] = 0;
    ((uint32_t *)sp)[-1] = 0;
    func_8008A584(thread, func, (void *)(sp - 8));
    W(thread, 0x84) = (uint32_t)func_8008D728;
    W(thread, 0xC) = (uint32_t)param;
    thread->stackBase = (uint8_t *)stack;
    thread->stackEnd = (uint32_t *)((uint8_t *)stack - stackSize);
    *thread->stackEnd = 0xDEADBABE;
    thread->error = 0;
    thread->specific[0] = 0;
    thread->specific[1] = 0;
    enabled = func_8008B060();
    if (OSErrorTable[0x10]) {
        W(thread, 0x19C) |= 0x900;
        *(uint16_t *)((uint8_t *)thread + 0x1A2) |= 1;
        W(thread, 0x194) = (__OSFpscrEnableBits & 0xF8) | 4;
        for (i = 0; i < 4; i++) {
            uint8_t *g = (uint8_t *)thread + i * 0x40;
            W(g, 0x94) = 0xFFFFFFFF; W(g, 0x90) = 0xFFFFFFFF; W(g, 0x1CC) = 0xFFFFFFFF; W(g, 0x1C8) = 0xFFFFFFFF;
            W(g, 0x9C) = 0xFFFFFFFF; W(g, 0x98) = 0xFFFFFFFF; W(g, 0x1D4) = 0xFFFFFFFF; W(g, 0x1D0) = 0xFFFFFFFF;
            W(g, 0xA4) = 0xFFFFFFFF; W(g, 0xA0) = 0xFFFFFFFF; W(g, 0x1DC) = 0xFFFFFFFF; W(g, 0x1D8) = 0xFFFFFFFF;
            W(g, 0xAC) = 0xFFFFFFFF; W(g, 0xA8) = 0xFFFFFFFF; W(g, 0x1E4) = 0xFFFFFFFF; W(g, 0x1E0) = 0xFFFFFFFF;
            W(g, 0xB4) = 0xFFFFFFFF; W(g, 0xB0) = 0xFFFFFFFF; W(g, 0x1EC) = 0xFFFFFFFF; W(g, 0x1E8) = 0xFFFFFFFF;
            W(g, 0xBC) = 0xFFFFFFFF; W(g, 0xB8) = 0xFFFFFFFF; W(g, 0x1F4) = 0xFFFFFFFF; W(g, 0x1F0) = 0xFFFFFFFF;
            W(g, 0xC4) = 0xFFFFFFFF; W(g, 0xC0) = 0xFFFFFFFF; W(g, 0x1FC) = 0xFFFFFFFF; W(g, 0x1F8) = 0xFFFFFFFF;
            W(g, 0xCC) = 0xFFFFFFFF; W(g, 0xC8) = 0xFFFFFFFF; W(g, 0x204) = 0xFFFFFFFF; W(g, 0x200) = 0xFFFFFFFF;
        }
    }
    {
        OSThreadView *tail = __OSActiveThreadQueueTail;
        if (tail == 0) __OSActiveThreadQueueHead = thread;
        else tail->activeNext = thread;
        thread->activePrev = tail;
        thread->activeNext = 0;
        __OSActiveThreadQueueTail = thread;
    }
    func_8008B088(enabled);
    return 1;
}
}
