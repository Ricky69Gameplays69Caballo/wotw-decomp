// Dolphin OS OSThread.c: __OSThreadInit (0x8008CE90), OSEnableScheduler (0x8008D044), __OSGetEffectivePriority (0x8008D0EC), __OSReschedule (0x8008D510).
#include <stdint.h>
extern "C" {

struct OSThread;
struct OSThreadQueue { OSThread *head; OSThread *tail; };
struct OSMutex;
struct OSMutexQueue { OSMutex *head; OSMutex *tail; };
struct OSThread {
    uint8_t context[0x2C8];          // OSContext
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
    OSMutexQueue queueMutex;         // +0x2F4
    OSThread *activeNext, *activePrev;   // +0x2FC / +0x300
    uint8_t *stackBase;              // +0x304
    uint32_t *stackEnd;              // +0x308
};
struct OSMutex {
    OSThreadQueue queue;             // +0
    OSThread *thread;                // +8
    int32_t count;                   // +0xC
    OSMutex *linkNext, *linkPrev;    // +0x10 / +0x14
};

int func_8008B060(void);                 // OSDisableInterrupts
int func_8008B088(int);                  // OSRestoreInterrupts
void func_8008CFE8(OSThreadQueue *);     // OSInitThreadQueue
void func_8008A560(void *);              // OSClearContext
void func_8008A398(void *);              // OSSetCurrentContext
void func_8008E79C(int);                 // OSClearStack
void func_8008D2E8(int);                 // SelectThread

#define DefaultThread (*reinterpret_cast<OSThread *>(0x801EDB10u))
#define RunQueue ((OSThreadQueue *)0x801ED6F8u)
#define IdleContext ((void *)(0x801ED6F8u + 0x730))
#define __OSActiveThreadQueue (*reinterpret_cast<OSThreadQueue *>(0x800000DCu))
#define __OSFPUContext (*reinterpret_cast<void **>(0x800000D8u))
#define __OSCurrentThread (*reinterpret_cast<OSThread **>(0x800000E4u))
#define RunQueueBits (*reinterpret_cast<uint32_t *>(0x802613A0u - 0x7958u))
#define RunQueueHint (*reinterpret_cast<int32_t *>(0x802613A0u - 0x7954u))
#define Reschedule (*reinterpret_cast<int32_t *>(0x802613A0u - 0x7950u))
#define SwitchThreadCallback (*reinterpret_cast<void (**)(OSThread *, OSThread *)>(0x802613A0u - 0x7EA8u))

void __OSThreadInit(void) {
    OSThread *thread = &DefaultThread;
    int prio;

    DefaultThread.state = 2;
    DefaultThread.attr = 1;
    DefaultThread.base = 16;
    DefaultThread.priority = 16;
    DefaultThread.suspend = 0;
    DefaultThread.val = (void *)-1;
    DefaultThread.mutex = 0;
    func_8008CFE8(&DefaultThread.queueJoin);
    DefaultThread.queueMutex.tail = 0;
    DefaultThread.queueMutex.head = 0;
    __OSFPUContext = &DefaultThread;
    func_8008A560(&DefaultThread);
    func_8008A398(&DefaultThread);
    DefaultThread.stackBase = (uint8_t *)0x8027AFC0u;
    DefaultThread.stackEnd = (uint32_t *)0x8025AFC0u;
    *DefaultThread.stackEnd = 0xDEADBABE;
    SwitchThreadCallback(__OSCurrentThread, &DefaultThread);
    __OSCurrentThread = &DefaultThread;
    func_8008E79C(0);
    RunQueueBits = 0;
    RunQueueHint = 0;
    for (prio = 0; prio <= 31; prio++) func_8008CFE8(&RunQueue[prio]);
    func_8008CFE8(&__OSActiveThreadQueue);
    {
        OSThread *tail = __OSActiveThreadQueue.tail;
        if (tail == 0) __OSActiveThreadQueue.head = thread;
        else tail->activeNext = thread;
        thread->activePrev = tail;
        thread->activeNext = 0;
        __OSActiveThreadQueue.tail = thread;
    }
    func_8008A560(IdleContext);
    Reschedule = 0;
}

int32_t OSEnableScheduler(void) {
    int enabled;
    int32_t count;
    enabled = func_8008B060();
    count = Reschedule--;
    func_8008B088(enabled);
    return count;
}

int32_t __OSGetEffectivePriority(OSThread *thread) {
    int32_t priority = thread->base;
    OSMutex *mutex;
    for (mutex = thread->queueMutex.head; mutex; mutex = mutex->linkNext) {
        OSThread *mutexThread = mutex->queue.head;
        if (mutexThread && mutexThread->priority < priority) priority = mutexThread->priority;
    }
    return priority;
}

void __OSReschedule(void) {
    if (RunQueueHint) func_8008D2E8(0);
}
}
