// Dolphin OS OSThread.c: OSCancelThread (0x8008D80C), OSResumeThread (0x8008D9C8), OSSuspendThread (0x8008DC50),
// OSSleepThread (0x8008DDC0), OSWakeupThread (0x8008DEAC).
#include <stdint.h>
extern "C" {

struct OSThread;
struct OSThreadQueue { OSThread *head; OSThread *tail; };
struct OSMutex { OSThreadQueue queue; OSThread *thread; int32_t count; OSMutex *linkNext, *linkPrev; };
struct OSThread {
    uint8_t context[0x2C8];
    uint16_t state;                  // +0x2C8
    uint16_t attr;                   // +0x2CA
    int32_t suspend;                 // +0x2CC
    int32_t priority;                // +0x2D0
    int32_t base;                    // +0x2D4
    void *val;                       // +0x2D8
    OSThreadQueue *queue;            // +0x2DC
    OSThread *linkNext, *linkPrev;   // +0x2E0 / +0x2E4
    OSThreadQueue queueJoin;         // +0x2E8
    OSMutex *mutex;                  // +0x2F0
    OSMutex *queueMutexHead, *queueMutexTail;   // +0x2F4 / +0x2F8
    OSThread *activeNext, *activePrev;          // +0x2FC / +0x300
};

int func_8008B060(void);                         // OSDisableInterrupts
int func_8008B088(int);                          // OSRestoreInterrupts
void func_8008D084(OSThread *);                  // UnsetRun
int32_t func_8008D0EC(OSThread *);               // __OSGetEffectivePriority
OSThread *func_8008D128(OSThread *, int32_t);    // SetEffectivePriority
void func_8008D2E8(int);                         // SelectThread
void func_8008A560(void *);                      // OSClearContext
void func_8008E980(OSThread *);                  // __OSUnlockAllMutex
void func_8008DEAC(OSThreadQueue *);             // OSWakeupThread

#define RunQueue ((OSThreadQueue *)0x801ED6F8u)
#define RunQueueBits (*reinterpret_cast<uint32_t *>(0x802613A0u - 0x7958u))
#define RunQueueHint (*reinterpret_cast<int32_t *>(0x802613A0u - 0x7954u))
#define __OSActiveThreadQueue (*reinterpret_cast<OSThreadQueue *>(0x800000DCu))
#define __OSCurrentThread (*reinterpret_cast<OSThread **>(0x800000E4u))

static inline void RemoveItem(OSThreadQueue *queue, OSThread *thread) {
    OSThread *next = thread->linkNext;
    OSThread *prev = thread->linkPrev;
    if (next == 0) queue->tail = prev;
    else next->linkPrev = prev;
    if (prev == 0) queue->head = next;
    else prev->linkNext = next;
}

static inline void AddTail(OSThreadQueue *queue, OSThread *thread) {
    OSThread *prev = queue->tail;
    if (prev == 0) queue->head = thread;
    else prev->linkNext = thread;
    thread->linkPrev = prev;
    thread->linkNext = 0;
    queue->tail = thread;
}

static inline void AddPrio(OSThreadQueue *queue, OSThread *thread) {
    OSThread *next;
    OSThread *prev;
    for (next = queue->head; next && next->priority <= thread->priority; next = next->linkNext) {}
    if (next == 0) {
        AddTail(queue, thread);
    } else {
        thread->linkNext = next;
        prev = next->linkPrev;
        next->linkPrev = thread;
        thread->linkPrev = prev;
        if (prev == 0) queue->head = thread;
        else prev->linkNext = thread;
    }
}

static inline void SetRun(OSThread *thread) {
    thread->queue = &RunQueue[thread->priority];
    AddTail(thread->queue, thread);
    RunQueueBits |= 1u << (31 - thread->priority);
    RunQueueHint = 1;
}

static inline void UpdatePriorityChain(OSThread *owner) {   // propagate a priority change along the chain of mutex owners
    while (owner) {
        int32_t prio;
        if (0 < owner->suspend) break;
        prio = func_8008D0EC(owner);
        if (owner->priority == prio) break;
        owner = func_8008D128(owner, prio);
    }
}

void OSCancelThread(OSThread *thread) {
    int enabled = func_8008B060();
    switch (thread->state) {
    case 1:
        if (!(0 < thread->suspend)) func_8008D084(thread);
        break;
    case 2:
        RunQueueHint = 1;
        break;
    case 4:
        RemoveItem(thread->queue, thread);
        thread->queue = 0;
        if (!(0 < thread->suspend) && thread->mutex) UpdatePriorityChain(thread->mutex->thread);
        break;
    default:
        func_8008B088(enabled);
        return;
    }
    func_8008A560(thread);
    if (thread->attr & 1) {
        OSThread *next = thread->activeNext;
        OSThread *prev = thread->activePrev;
        if (next == 0) __OSActiveThreadQueue.tail = prev;
        else next->activePrev = prev;
        if (prev == 0) __OSActiveThreadQueue.head = next;
        else prev->activeNext = next;
        thread->state = 0;
    } else {
        thread->state = 8;
    }
    func_8008E980(thread);
    func_8008DEAC(&thread->queueJoin);
    if (RunQueueHint) func_8008D2E8(0);
    func_8008B088(enabled);
}

int32_t OSResumeThread(OSThread *thread) {
    int enabled = func_8008B060();
    int32_t suspendCount = thread->suspend--;
    if (thread->suspend < 0) {
        thread->suspend = 0;
    } else if (thread->suspend == 0) {
        switch (thread->state) {
        case 1: {
            int32_t prio = thread->base;
            OSMutex *mutex;
            for (mutex = thread->queueMutexHead; mutex; mutex = mutex->linkNext) {
                OSThread *head = mutex->queue.head;
                if (head && head->priority < prio) prio = head->priority;
            }
            thread->priority = prio;
            SetRun(thread);
            break;
        }
        case 4: {
            int32_t prio;
            OSMutex *mutex;
            RemoveItem(thread->queue, thread);
            prio = thread->base;
            for (mutex = thread->queueMutexHead; mutex; mutex = mutex->linkNext) {
                OSThread *head = mutex->queue.head;
                if (head && head->priority < prio) prio = head->priority;
            }
            thread->priority = prio;
            AddPrio(thread->queue, thread);
            if (thread->mutex) UpdatePriorityChain(thread->mutex->thread);
            break;
        }
        }
        if (RunQueueHint) func_8008D2E8(0);
    }
    func_8008B088(enabled);
    return suspendCount;
}

int32_t OSSuspendThread(OSThread *thread) {
    int enabled = func_8008B060();
    int32_t suspendCount = thread->suspend++;
    if (suspendCount == 0) {
        switch (thread->state) {
        case 2:
            RunQueueHint = 1;
            thread->state = 1;
            break;
        case 1:
            func_8008D084(thread);
            break;
        case 4:
            RemoveItem(thread->queue, thread);
            thread->priority = 32;
            AddTail(thread->queue, thread);
            if (thread->mutex) UpdatePriorityChain(thread->mutex->thread);
            break;
        }
        if (RunQueueHint) func_8008D2E8(0);
    }
    func_8008B088(enabled);
    return suspendCount;
}

void OSSleepThread(OSThreadQueue *queue) {
    int enabled = func_8008B060();
    OSThread *currentThread = __OSCurrentThread;
    currentThread->state = 4;
    currentThread->queue = queue;
    AddPrio(queue, currentThread);
    RunQueueHint = 1;
    if (RunQueueHint) func_8008D2E8(0);
    func_8008B088(enabled);
}

void OSWakeupThread(OSThreadQueue *queue) {
    OSThread *thread;
    int enabled = func_8008B060();
    while ((thread = queue->head) != 0) {
        OSThread *next = thread->linkNext;
        if (next == 0) queue->tail = 0;
        else next->linkPrev = 0;
        queue->head = next;
        thread->state = 1;
        if (!(0 < thread->suspend)) SetRun(thread);
    }
    if (RunQueueHint) func_8008D2E8(0);
    func_8008B088(enabled);
}
}
