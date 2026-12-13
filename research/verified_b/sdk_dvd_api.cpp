// Dolphin SDK dvd.c public API (0x80094E98..0x80095B5C): the request issuers (absolute read, read for the boot
// sequence, disk ID, prepare / cancel / stop stream, inquiry -- each fills the command block {command +8, state +0xC,
// offset +0x10, length +0x14, address +0x18, transferred +0x20, callback +0x28}, invalidates the destination for
// reads when auto-invalidation is on, queues it and starts the state machine if the drive is idle), DVDReset,
// DVDGetCommandBlockStatus, DVDGetDriveStatus, DVDSetAutoInvalidation, DVDResume, DVDCancelAsync (per block state:
// done -> callback, busy -> break the transfer, waiting -> dequeue, error states -> abandon and restart),
// the synchronous-cancel wake-up callback, DVDGetCurrentDiskID, DVDCheckDisk and DVDTestAlarm.
#include <stdint.h>

#define SDA(off) (*(volatile uint32_t *)(0x802613A0u - (off)))
#define autoInvalidation SDA(0x7E34)
#define executing SDA(0x78E0)
#define PauseFlag SDA(0x78D4)
#define PausingFlag SDA(0x78D0)
#define FatalErrorFlag SDA(0x78C8)
#define Canceling SDA(0x78C0)
#define CancelCallback SDA(0x78BC)
#define ResumeFromHere SDA(0x78B8)
#define DUMMY 0x801EF420u
#define BLK(b, off) (*(volatile uint32_t *)((uint32_t)(b) + (off)))
#define DI(off) (*(volatile uint32_t *)(0xCC006000u + (off)))

typedef void (*DVDCallback)(int result, void *block);

extern "C" {
void func_80089CF4(uint32_t addr, uint32_t len);   // DCInvalidateRange
int func_8008B060(void);
int func_8008B088(int level);
int func_80095B98(int prio, void *block);          // __DVDPushWaitingQueue
int func_80095CF8(void *block);                    // __DVDDequeueWaitingQueue
void func_80094310(void);                          // stateReady
void func_80096F6C(void);                          // DVDLowReset
int func_80097028(void);                           // DVDLowBreak
uint32_t func_8009703C(void);                      // DVDLowClearCallback
void func_8008DEAC(uint32_t queue);                // OSWakeupThread
int func_8009709C(uint32_t alarm);                 // __DVDLowTestAlarm

static int issue(int prio, void *block) {
    if (autoInvalidation != 0) {
        uint32_t cmd = BLK(block, 8);
        if (cmd == 1 || cmd - 4 <= 1 || cmd == 0xE)
            func_80089CF4(BLK(block, 0x18), BLK(block, 0x14));
    }
    int level = func_8008B060();
    BLK(block, 0xC) = 2;
    int r = func_80095B98(prio, block);
    if (executing == 0 && PauseFlag == 0)
        func_80094310();
    func_8008B088(level);
    return r;
}

int func_80094E98(void *b, uint32_t addr, uint32_t len, uint32_t off, uint32_t cb, int prio) {   // DVDReadAbsAsyncPrio
    BLK(b, 8) = 1;
    BLK(b, 0x18) = addr;
    BLK(b, 0x14) = len;
    BLK(b, 0x10) = off;
    BLK(b, 0x20) = 0;
    BLK(b, 0x28) = cb;
    return issue(prio, b);
}

int func_80094F74(void *b, uint32_t addr, uint32_t len, uint32_t off, uint32_t cb) {   // DVDReadAbsAsyncForBS
    BLK(b, 8) = 4;
    BLK(b, 0x18) = addr;
    BLK(b, 0x14) = len;
    BLK(b, 0x10) = off;
    BLK(b, 0x20) = 0;
    BLK(b, 0x28) = cb;
    return issue(2, b);
}

int func_80095044(void *b, uint32_t addr, uint32_t cb) {   // DVDReadDiskID
    BLK(b, 8) = 5;
    BLK(b, 0x18) = addr;
    BLK(b, 0x14) = 0x20;
    BLK(b, 0x10) = 0;
    BLK(b, 0x20) = 0;
    BLK(b, 0x28) = cb;
    return issue(2, b);
}

int func_80095118(void *b, uint32_t len, uint32_t off, uint32_t cb) {   // DVDPrepareStreamAbsAsync
    BLK(b, 8) = 6;
    BLK(b, 0x14) = len;
    BLK(b, 0x10) = off;
    BLK(b, 0x28) = cb;
    return issue(1, b);
}

int func_800951DC(void *b, uint32_t cb) {   // DVDCancelStreamAsync
    BLK(b, 8) = 7;
    BLK(b, 0x28) = cb;
    return issue(1, b);
}

int func_80095298(void *b, uint32_t cb) {   // DVDStopStreamAtEndAsync
    BLK(b, 8) = 8;
    BLK(b, 0x28) = cb;
    return issue(1, b);
}

int func_80095354(void *b, uint32_t addr, uint32_t cb) {   // DVDInquiryAsync
    BLK(b, 8) = 0xE;
    BLK(b, 0x18) = addr;
    BLK(b, 0x14) = 0x20;
    BLK(b, 0x20) = 0;
    BLK(b, 0x28) = cb;
    return issue(2, b);
}

void func_80095424(void) {   // DVDReset
    func_80096F6C();
    DI(0) = 0x2A;
    DI(4) = DI(4);
    SDA(0x78A8) = 0;
    ResumeFromHere = 0;
}

int func_80095468(void *b) {   // DVDGetCommandBlockStatus
    int level = func_8008B060();
    int s = (int)BLK(b, 0xC);
    int r = s == 3 ? 1 : s;
    func_8008B088(level);
    return r;
}

int func_800954B4(void) {   // DVDGetDriveStatus
    int level = func_8008B060();
    int r;
    if (FatalErrorFlag != 0) {
        r = -1;
    } else if (PausingFlag != 0) {
        r = 8;
    } else {
        uint32_t e = executing;
        if (e == 0 || e == DUMMY) {
            r = 0;
        } else {
            int l2 = func_8008B060();
            r = (int)BLK(e, 0xC);
            if (r == 3)
                r = 1;
            func_8008B088(l2);
        }
    }
    func_8008B088(level);
    return r;
}

uint32_t func_80095560(uint32_t v) {   // DVDSetAutoInvalidation
    uint32_t old = autoInvalidation;
    autoInvalidation = v;
    return old;
}

void func_80095570(void) {   // DVDResume
    int level = func_8008B060();
    PauseFlag = 0;
    if (PausingFlag != 0) {
        PausingFlag = 0;
        func_80094310();
    }
    func_8008B088(level);
}

int func_800955C0(void *b, DVDCallback cb) {   // DVDCancelAsync
    int level = func_8008B060();
    switch ((int)BLK(b, 0xC)) {
    case -1:
    case 0:
    case 10:
        if (cb)
            cb(0, b);
        break;
    case 1:
        if (Canceling != 0) {
            func_8008B088(level);
            return 0;
        }
        CancelCallback = (uint32_t)cb;
        Canceling = 1;
        if (BLK(b, 8) == 4 || BLK(b, 8) == 1)
            func_80097028();
        break;
    case 2: {
        func_80095CF8(b);
        BLK(b, 0xC) = 10;
        DVDCallback bcb = (DVDCallback)BLK(b, 0x28);
        if (bcb)
            bcb(-3, b);
        if (cb)
            cb(0, b);
        break;
    }
    case 3: {
        int cmd = (int)BLK(b, 8);
        if (cmd == 0xD || (cmd >= 4 && cmd < 6) || cmd == 0xF) {
            if (cb)
                cb(0, b);
        } else {
            if (Canceling != 0) {
                func_8008B088(level);
                return 0;
            }
            CancelCallback = (uint32_t)cb;
            Canceling = 1;
        }
        break;
    }
    case 4:
    case 5:
    case 6:
    case 7:
    case 11: {
        if (func_8009703C() != 0x8009422Cu) {
            func_8008B088(level);
            return 0;
        }
        if (BLK(b, 0xC) == 4)
            ResumeFromHere = 3;
        if (BLK(b, 0xC) == 5)
            ResumeFromHere = 4;
        if (BLK(b, 0xC) == 6)
            ResumeFromHere = 1;
        if (BLK(b, 0xC) == 11)
            ResumeFromHere = 2;
        if (BLK(b, 0xC) == 7)
            ResumeFromHere = 7;
        executing = DUMMY;
        BLK(b, 0xC) = 10;
        DVDCallback bcb = (DVDCallback)BLK(b, 0x28);
        if (bcb)
            bcb(-3, b);
        if (cb)
            cb(0, b);
        func_80094310();
        break;
    }
    }
    func_8008B088(level);
    return 1;
}

void func_800958E8(int result, void *b) {   // cbForCancelSync
    func_8008DEAC(0x80259AB8u);
}

uint32_t func_8009590C(void) { return 0x80000000u; }   // DVDGetCurrentDiskID

int func_80095914(void) {   // DVDCheckDisk
    int level = func_8008B060();
    int s, r = 0;
    if (FatalErrorFlag != 0) {
        s = -1;
    } else if (PausingFlag != 0) {
        s = 8;
    } else {
        uint32_t e = executing;
        s = (e == 0 || e == DUMMY) ? 0 : (int)BLK(e, 0xC);
    }
    switch (s) {
    case 1:
    case 2:
    case 9:
    case 10:
        r = 1;
        break;
    case -1:
    case 3:
    case 4:
    case 5:
    case 6:
    case 7:
    case 11:
        r = 0;
        break;
    case 0:
    case 8: {
        uint32_t cvr = DI(4);
        if (((cvr >> 2) & 1) || (cvr & 1))
            r = 0;
        else
            r = ResumeFromHere != 0 ? 0 : 1;
        break;
    }
    }
    func_8008B088(level);
    return r;
}

int func_80095B28(uint32_t alarm) {   // DVDTestAlarm
    if (alarm == 0x801EF450u)
        return 1;
    return func_8009709C(alarm);
}
}
