// Dolphin OS OSReset.c: OSRegisterResetFunction (0x8008BBBC), OSResetSystem (0x8008BCF8), OSGetResetCode (0x8008BFB0).
#include <stdint.h>
extern "C" {

struct OSResetFunctionInfo {
    int (*func)(int final);       // +0
    uint32_t priority;            // +4
    OSResetFunctionInfo *next;    // +8
    OSResetFunctionInfo *prev;    // +0xC
};
struct OSResetQueue { OSResetFunctionInfo *head; OSResetFunctionInfo *tail; };
struct OSThreadView { uint8_t pad[0x2C8]; uint16_t state; uint8_t pad2[0x2FC - 0x2CA]; OSThreadView *activeNext; };
struct OSSramView { uint8_t pad[0x13]; uint8_t flags; };

#define ResetFunctionQueue (*reinterpret_cast<OSResetQueue *>(0x802613A0u - 0x7988u))
#define ResetCallbackFlag (*reinterpret_cast<uint32_t *>(0x802613A0u - 0x7980u))
#define ActiveThreads (*reinterpret_cast<OSThreadView **>(0x800000DCu))

void func_8008D004(void);                    // OSDisableScheduler
void func_8008D044(void);                    // OSEnableScheduler
void func_80089C08(void);                    // __OSStopAudioSystem
uint32_t func_8009A9D0(uint32_t);            // __PADDisableRecalibration
int func_8008CA7C(void);                     // __OSSyncSram
OSSramView *func_8008C640(void);             // __OSLockSram
void func_8008CA34(int);                     // __OSUnlockSram
int func_8008B060(void);                     // OSDisableInterrupts
void func_80089E30(void);                    // LCDisable
void func_80089E0C(void);                    // ICFlashInvalidate / cache disable helper
void func_8008BC40(uint32_t);                // __OSDoHotReset
void func_8008D80C(OSThreadView *);          // OSCancelThread
void func_8008EBB8(uint32_t, uint32_t);      // __OSReboot
void *func_80082874(void *dst, int v, uint32_t n);   // memset

void OSRegisterResetFunction(OSResetFunctionInfo *func) {
    OSResetFunctionInfo *tmp;
    OSResetFunctionInfo *iter;

    for (iter = ResetFunctionQueue.head; iter && iter->priority <= func->priority; iter = iter->next) {}
    if (iter == 0) {
        tmp = ResetFunctionQueue.tail;
        if (tmp == 0) ResetFunctionQueue.head = func;
        else tmp->next = func;
        func->prev = tmp;
        func->next = 0;
        ResetFunctionQueue.tail = func;
        return;
    }
    func->next = iter;
    tmp = iter->prev;
    iter->prev = func;
    func->prev = tmp;
    if (tmp == 0) ResetFunctionQueue.head = func;
    else tmp->next = func;
}

static int running = 0;

void OSResetSystem(int reset, uint32_t resetCode, int forceMenu) {
    int rc;
    int enabled;
    OSResetFunctionInfo *info;
    OSThreadView *thread;
    OSThreadView *next;
    uint32_t disableRecalibration = 0;
    OSSramView *sram;
    (void)running;

    func_8008D004();
    func_80089C08();
    if (reset == 2 || (reset == 0 && ResetCallbackFlag != 0)) disableRecalibration = func_8009A9D0(1);
    do {
        rc = 0;
        for (info = ResetFunctionQueue.head; info && !rc; info = info->next) rc |= !info->func(0);
        rc |= !func_8008CA7C();
    } while (!(rc == 0));
    if (reset == 1 && forceMenu) {
        sram = func_8008C640();
        sram->flags |= 0x40;
        func_8008CA34(1);
        while (!func_8008CA7C()) {}
    }
    enabled = func_8008B060();
    (void)enabled;
    rc = 0;
    for (info = ResetFunctionQueue.head; info && !rc; info = info->next) rc |= !info->func(1);
    func_8008CA7C();
    func_80089E30();
    if (reset == 1) {
        func_8008B060();
        *(volatile uint16_t *)0xCC002002u = 0;
        func_80089E0C();
        func_8008BC40(resetCode << 3);
    } else if (reset == 0) {
        *(uint32_t *)0x800030ECu = ResetCallbackFlag;
        if (ResetCallbackFlag) func_8009A9D0(disableRecalibration);
        for (thread = ActiveThreads; thread; thread = next) {
            next = thread->activeNext;
            switch (thread->state) {
            case 1:
            case 4:
                func_8008D80C(thread);
                break;
            }
        }
        func_8008D044();
        func_8008EBB8(resetCode, forceMenu);
    }
    for (thread = ActiveThreads; thread; thread = next) {
        next = thread->activeNext;
        switch (thread->state) {
        case 1:
        case 4:
            func_8008D80C(thread);
            break;
        }
    }
    func_80082874((void *)0x80000040u, 0, 0x8C);
    func_80082874((void *)0x800000D4u, 0, 0x14);
    func_80082874((void *)0x800000F4u, 0, 4);
    func_80082874((void *)0x80003000u, 0, 0xC0);
    func_80082874((void *)0x800030C8u, 0, 0xC);
    func_80082874((void *)0x800030E2u, 0, 1);
    func_8009A9D0(disableRecalibration);
}

uint32_t OSGetResetCode(void) {
    if (*(volatile uint8_t *)0x800030E2u != 0) return 0x80000000u;
    return (*(volatile uint32_t *)0xCC003024u & ~7u) >> 3;
}
}
