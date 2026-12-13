// Dolphin SDK dvdqueue.c (0x80095B60..0x80095D54): the four priority waiting queues of DVD command blocks at
// 0x801EF478 (circular doubly linked lists, head = {next, prev}), and dvderror.c: ErrorCode2Num (0x80095D58, index
// of a drive error code in the 18-entry table 0x80186588) and __DVDStoreErrorCode (0x80095E74, records the last
// error in SRAM byte +0x24).
#include <stdint.h>

struct DVDQueue {
    DVDQueue *next;
    DVDQueue *prev;
};

#define WaitingQueue ((DVDQueue *)0x801EF478u)

extern "C" {
int func_8008B060(void);            // OSDisableInterrupts
int func_8008B088(int level);       // OSRestoreInterrupts
uint8_t *func_8008C69C(void);       // __OSLockSram
int func_8008CA58(int commit);      // __OSUnlockSram

void func_80095B60(void) {
    for (int i = 0; i < 4; i++) {
        WaitingQueue[i].next = &WaitingQueue[i];
        WaitingQueue[i].prev = &WaitingQueue[i];
    }
}

int func_80095B98(int prio, DVDQueue *block) {
    int level = func_8008B060();
    DVDQueue *q = &WaitingQueue[prio];
    q->prev->next = block;
    block->prev = q->prev;
    block->next = q;
    q->prev = block;
    func_8008B088(level);
    return 1;
}

DVDQueue *func_80095C00(void) {
    int level = func_8008B060();
    for (int i = 0; i < 4; i++) {
        if (WaitingQueue[i].next != &WaitingQueue[i]) {
            func_8008B088(level);
            level = func_8008B060();
            DVDQueue *q = &WaitingQueue[i];
            DVDQueue *t = q->next;
            q->next = t->next;
            t->next->prev = q;
            func_8008B088(level);
            t->next = 0;
            t->prev = 0;
            return t;
        }
    }
    func_8008B088(level);
    return 0;
}

int func_80095CA0(void) {
    int level = func_8008B060();
    for (int i = 0; i < 4; i++) {
        if (WaitingQueue[i].next != &WaitingQueue[i]) {
            func_8008B088(level);
            return 1;
        }
    }
    func_8008B088(level);
    return 0;
}

int func_80095CF8(DVDQueue *block) {
    int level = func_8008B060();
    DVDQueue *prev = block->prev;
    DVDQueue *next = block->next;
    if (prev == 0 || next == 0) {
        func_8008B088(level);
        return 0;
    }
    prev->next = next;
    next->prev = prev;
    func_8008B088(level);
    return 1;
}

uint8_t func_80095D58(uint32_t code) {
    const volatile uint32_t *tab = (const volatile uint32_t *)0x80186588u;
    for (uint32_t i = 0; i < 18; i++)
        if (code == tab[i])
            return (uint8_t)i;
    if (code >= 0x100000 && code <= 0x100008)
        return 17;
    return 29;
}

void func_80095E74(uint32_t err) {
    uint8_t num;
    if (err == 0x01234567) {
        num = 0xFF;
    } else if (err == 0x01234568) {
        num = 0xFE;
    } else {
        uint32_t hi = err >> 24;
        uint8_t e = func_80095D58(err & 0xFFFFFF);
        if (hi >= 6)
            hi = 6;
        num = (uint8_t)(e + hi * 30);
    }
    func_8008C69C()[0x24] = num;
    func_8008CA58(1);
}
}
