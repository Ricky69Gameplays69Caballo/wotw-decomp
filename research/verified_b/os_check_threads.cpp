// Dolphin OS OSThread.c: OSCheckActiveThreads (0x8008E04C, named func_8008E04C in the inventory) - consistency checker of the thread queues.
#include <stdint.h>
extern "C" {

struct OSThread;
struct OSThreadQueue { OSThread *head; OSThread *tail; };
struct OSMutex { OSThreadQueue queue; OSThread *thread; int32_t count; OSMutex *linkNext, *linkPrev; };
struct OSThread {
    uint8_t context[0x2C8];
    uint16_t state;                  // +0x2C8
    uint16_t attr;
    int32_t suspend;                 // +0x2CC
    int32_t priority;                // +0x2D0
    int32_t base;                    // +0x2D4
    void *val;
    OSThreadQueue *queue;            // +0x2DC
    OSThread *linkNext, *linkPrev;   // +0x2E0 / +0x2E4
    OSThreadQueue queueJoin;         // +0x2E8
    OSMutex *mutex;                  // +0x2F0
    OSMutex *queueMutexHead, *queueMutexTail;   // +0x2F4 / +0x2F8
    OSThread *activeNext, *activePrev;          // +0x2FC / +0x300
    uint8_t *stackBase;
    uint32_t *stackEnd;              // +0x308
};

int func_8008B060(void);                         // OSDisableInterrupts
int func_8008B088(int);                          // OSRestoreInterrupts
void func_8008A9B4(const char *fmt, ...);        // OSReport
void func_8008AA34(const char *file, int line, const char *msg, ...);   // OSPanic
int func_8008DFB0(OSThreadQueue *);              // CheckThreadQueue
int func_8008EAF0(OSThread *);                   // __OSCheckDeadLock
int func_8008EB28(OSThread *);                   // __OSCheckMutexes

#define OSReport func_8008A9B4
#define OSPanic func_8008AA34
#define RunQueue ((OSThreadQueue *)0x801ED6F8u)
#define RunQueueBits (*reinterpret_cast<uint32_t *>(0x802613A0u - 0x7958u))
#define __OSActiveThreadQueue (*reinterpret_cast<OSThreadQueue *>(0x800000DCu))
#define STR(off) ((const char *)(0x80185368u + (off)))
#define HALT_MSG ((const char *)(0x802613A0u - 0x7EA4u))
#define FAIL(off, line) do { OSReport(STR(off), (line)); OSPanic(STR(0x60), (line), HALT_MSG); } while (0)

static int IsMember(OSThreadQueue *queue, OSThread *thread) {
    OSThread *t;
    for (t = queue->head; t; t = t->linkNext) {
        if (thread == t) return 1;
    }
    return 0;
}

static int32_t EffectivePriority(OSThread *thread) {
    int32_t prio = thread->base;
    OSMutex *mutex;
    for (mutex = thread->queueMutexHead; mutex; mutex = mutex->linkNext) {
        OSThread *head = mutex->queue.head;
        if (head && head->priority < prio) prio = head->priority;
    }
    return prio;
}

int32_t func_8008E04C(void) {
    OSThread *thread;
    int32_t prio;
    int32_t total = 0;
    int enabled = func_8008B060();

    for (prio = 0; prio <= 31; prio++) {
        OSThreadQueue *q = &RunQueue[prio];
        if (RunQueueBits & (1u << (31 - prio))) {
            if (q->head == 0 || q->tail == 0) FAIL(0x0, 0x5C1);
        } else {
            if (q->head != 0 || q->tail != 0) FAIL(0x6C, 0x5C6);
        }
        if (!func_8008DFB0(q)) FAIL(0xCC, 0x5C8);
    }
    if (__OSActiveThreadQueue.head && __OSActiveThreadQueue.head->activePrev != 0) FAIL(0x114, 0x5CD);
    if (__OSActiveThreadQueue.tail && __OSActiveThreadQueue.tail->activeNext != 0) FAIL(0x194, 0x5CF);

    for (thread = __OSActiveThreadQueue.head; thread; thread = thread->activeNext) {
        total++;
        if (thread->activeNext && thread != thread->activeNext->activePrev) FAIL(0x214, 0x5D7);
        if (thread->activePrev && thread != thread->activePrev->activeNext) FAIL(0x290, 0x5D9);
        if (*thread->stackEnd != 0xDEADBABE) FAIL(0x30C, 0x5DC);
        if (thread->priority < 0 || thread->priority > 32) FAIL(0x360, 0x5DF);
        if (thread->suspend < 0) FAIL(0x3D4, 0x5E0);
        if (!func_8008DFB0(&thread->queueJoin)) FAIL(0x410, 0x5E1);
        switch (thread->state) {
        case 1:
            if (thread->suspend <= 0) {
                if (thread->queue != &RunQueue[thread->priority]) FAIL(0x45C, 0x5E7);
                if (!IsMember(&RunQueue[thread->priority], thread)) FAIL(0x4B0, 0x5E8);
                if (thread->priority != EffectivePriority(thread)) FAIL(0x504, 0x5E9);
            }
            break;
        case 2:
            if (thread->suspend > 0) FAIL(0x560, 0x5ED);
            if (thread->queue != 0) FAIL(0x5A4, 0x5EE);
            if (thread->priority != EffectivePriority(thread)) FAIL(0x504, 0x5EF);
            break;
        case 4:
            if (thread->queue == 0) FAIL(0x5E0, 0x5F2);
            if (!func_8008DFB0(thread->queue)) FAIL(0x61C, 0x5F3);
            if (!IsMember(thread->queue, thread)) FAIL(0x660, 0x5F4);
            if (thread->suspend <= 0) {
                if (thread->priority != EffectivePriority(thread)) FAIL(0x504, 0x5F7);
            } else {
                if (thread->priority != 32) FAIL(0x6A4, 0x5FB);
            }
            if (func_8008EAF0(thread)) FAIL(0x6E0, 0x5FD);
            break;
        case 8:
            if (thread->queueMutexHead != 0 || thread->queueMutexTail != 0) FAIL(0x720, 0x601);
            break;
        default:
            OSReport(STR(0x788), thread->state, thread);
            OSPanic(STR(0x60), 0x607, HALT_MSG);
            break;
        }
        if (!func_8008EB28(thread)) FAIL(0x7D0, 0x60C);
    }
    func_8008B088(enabled);
    return total;
}
}
