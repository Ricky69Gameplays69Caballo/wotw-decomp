// Dolphin SDK dvd.c state machine, part 3: stateReady (0x80094310: picks the next waiting block, fails it at once
// after a fatal error, resumes an interrupted recovery -- wait for cover / cover closed / fatal -- or starts it) and
// stateBusy (0x80094540: issues the low-level command for the block's command type -- read in 512 KB chunks, seek,
// stop motor, disk ID, stream prepare / cancel / stop / status queries, audio buffer config, inquiry; unknown
// commands go to the optional-command hook at 0x80259570).
#include <stdint.h>

#define SDA(off) (*(volatile uint32_t *)(0x802613A0u - (off)))
#define executing SDA(0x78E0)
#define PauseFlag SDA(0x78D4)
#define PausingFlag SDA(0x78D0)
#define AutoFinishing SDA(0x78CC)
#define FatalErrorFlag SDA(0x78C8)
#define CurrCommand SDA(0x78C4)
#define ResumeFromHere SDA(0x78B8)
#define LastState SDA(0x788C)
#define DUMMY 0x801EF420u
#define TMP 0x801EF3E0u
#define CB 0x80094860u
#define BLK(b, off) (*(volatile uint32_t *)((uint32_t)(b) + (off)))
#define DICVR (*(volatile uint32_t *)0xCC006004u)

typedef void (*DVDCallback)(int result, uint32_t block);

extern "C" {
int func_80095CA0(void);                     // __DVDCheckWaitingQueue
uint32_t func_80095C00(void);                // __DVDPopWaitingQueue
int func_80096B28(uint32_t cb);              // DVDLowWaitCoverClose
void func_80095B60(void);                    // __DVDClearWaitingQueue
void func_80095424(void);                    // DVDReset
void func_80089018(uint32_t alarm);          // OSCreateAlarm
void func_80089278(uint32_t alarm, uint64_t ticks, uint32_t h);   // OSSetAlarm
void func_80095E74(uint32_t err);            // __DVDStoreErrorCode
int func_80096BF8(uint32_t cb);              // DVDLowStopMotor
int func_80096B54(uint32_t addr, uint32_t cb);   // DVDLowReadDiskID
int func_800967FC(uint32_t addr, uint32_t len, uint32_t off, uint32_t cb);   // DVDLowRead
int func_80096A94(uint32_t off, uint32_t cb);    // DVDLowSeek
int func_80096E44(uint32_t sub, uint32_t cb);    // DVDLowRequestAudioStatus
int func_80096DAC(uint32_t sub, uint32_t len, uint32_t off, uint32_t cb);   // DVDLowAudioStream
int func_80096ED0(uint32_t enable, uint32_t size, uint32_t cb);             // DVDLowAudioBufferConfig
int func_80096D10(uint32_t addr, uint32_t cb);   // DVDLowInquiry

void func_80094540(uint32_t block);

void func_80094310(void) {   // stateReady
    if (func_80095CA0() == 0) {
        executing = 0;
        return;
    }
    if (PauseFlag != 0) {
        PausingFlag = 1;
        executing = 0;
        return;
    }
    executing = func_80095C00();
    if (FatalErrorFlag != 0) {
        BLK(executing, 0xC) = 0xFFFFFFFFu;
        uint32_t b = executing;
        executing = TMP + 0x40;
        DVDCallback cb = (DVDCallback)BLK(b, 0x28);
        if (cb)
            cb(-1, b);
        func_80094310();
        return;
    }
    uint32_t b = executing;
    CurrCommand = BLK(b, 8);
    if (ResumeFromHere == 0) {
        BLK(b, 0xC) = 1;
        func_80094540(executing);
        return;
    }
    switch ((int)ResumeFromHere) {
    case 2:
        BLK(b, 0xC) = 11;
        func_80096B28(0x8009422Cu);
        break;
    case 3:
        BLK(b, 0xC) = 4;
        func_80096B28(0x8009422Cu);
        break;
    case 4:
        BLK(b, 0xC) = 5;
        func_80096B28(0x8009422Cu);
        break;
    case 1:
    case 6:
    case 7: {
        BLK(b, 0xC) = 3;
        uint32_t cmd = CurrCommand;
        if (cmd == 0xD || (int)cmd == 4 || (int)cmd == 5 || cmd == 0xF) {
            func_80095B60();
            uint32_t e = executing;
            executing = TMP + 0x40;
            DVDCallback cb = (DVDCallback)BLK(e, 0x28);
            if (cb)
                cb(-4, e);
            func_80094310();
        } else {
            func_80095424();
            func_80089018(TMP + 0x70);
            uint32_t ticks = ((uint32_t)(((uint64_t)0x10624DD3u * (*(volatile uint32_t *)0x800000F8u >> 2)) >> 32) >> 6) * 0x47E;
            func_80089278(TMP + 0x70, ticks, 0x80094054u);
        }
        break;
    }
    case 5:
        BLK(b, 0xC) = 0xFFFFFFFFu;
        func_80095E74(SDA(0x78B4));
        func_80096BF8(0x8009349Cu);
        break;
    }
    ResumeFromHere = 0;
}

void func_80094540(uint32_t b) {   // stateBusy
    LastState = 0x80094540u;
    switch (BLK(b, 8)) {
    case 5:
        DICVR = DICVR;
        BLK(b, 0x1C) = 0x20;
        func_80096B54(BLK(b, 0x18), CB);
        break;
    case 1:
    case 4:
        if (BLK(b, 0x14) == 0) {
            uint32_t e = executing;
            executing = DUMMY;
            BLK(e, 0xC) = 0;
            DVDCallback cb = (DVDCallback)BLK(e, 0x28);
            if (cb)
                cb(0, e);
            func_80094310();
        } else {
            DICVR = DICVR;
            uint32_t left = BLK(b, 0x14) - BLK(b, 0x20);
            BLK(b, 0x1C) = left <= 0x80000 ? left : 0x80000;
            func_800967FC(BLK(b, 0x18) + BLK(b, 0x20), BLK(b, 0x1C), BLK(b, 0x10) + BLK(b, 0x20), CB);
        }
        break;
    case 2:
        DICVR = DICVR;
        func_80096A94(BLK(b, 0x10), CB);
        break;
    case 3:
    case 15:
        func_80096BF8(CB);
        break;
    case 6:
        DICVR = DICVR;
        if (AutoFinishing != 0) {
            BLK(executing, 0x1C) = 0;
            func_80096E44(0, CB);
        } else {
            BLK(executing, 0x1C) = 1;
            func_80096DAC(0, BLK(b, 0x14), BLK(b, 0x10), CB);
        }
        break;
    case 7:
        DICVR = DICVR;
        func_80096DAC(0x10000, 0, 0, CB);
        break;
    case 8:
        DICVR = DICVR;
        AutoFinishing = 1;
        func_80096DAC(0, 0, 0, CB);
        break;
    case 9:
        DICVR = DICVR;
        func_80096E44(0, CB);
        break;
    case 10:
        DICVR = DICVR;
        func_80096E44(0x10000, CB);
        break;
    case 11:
        DICVR = DICVR;
        func_80096E44(0x20000, CB);
        break;
    case 12:
        DICVR = DICVR;
        func_80096E44(0x30000, CB);
        break;
    case 13:
        DICVR = DICVR;
        func_80096ED0(BLK(b, 0x10), BLK(b, 0x14), CB);
        break;
    case 14:
        DICVR = DICVR;
        BLK(b, 0x1C) = 0x20;
        func_80096D10(BLK(b, 0x18), CB);
        break;
    default:
        ((void (*)(uint32_t, uint32_t))SDA(0x7E30))(b, CB);
        break;
    }
}

// cbForStateBusy (0x80094860): completion of the command issued by stateBusy.
#define Canceling SDA(0x78C0)
#define CancelCallback SDA(0x78BC)
#define NumInternalRetry SDA(0x78AC)
#define ResetRequired SDA(0x78A8)
#define DI(off) (*(volatile uint32_t *)(0xCC006000u + (off)))

void func_80095424(void);
void func_8009349C(uint32_t intType);
int func_80096C84(uint32_t cb);

static inline void finish(int result_from_transfer) {
    uint32_t e = executing;
    executing = DUMMY;
    BLK(e, 0xC) = 0;
    DVDCallback cb = (DVDCallback)BLK(e, 0x28);
    if (cb)
        cb(result_from_transfer ? (int)BLK(e, 0x20) : 0, e);
    func_80094310();
}

static inline int cancel_now(int set_resume, uint32_t resume) {
    if (Canceling == 0)
        return 0;
    uint32_t e = executing;
    if (set_resume)
        ResumeFromHere = resume;
    Canceling = 0;
    executing = DUMMY;
    BLK(e, 0xC) = 10;
    DVDCallback cb = (DVDCallback)BLK(e, 0x28);
    if (cb)
        cb(-3, e);
    DVDCallback cc = (DVDCallback)CancelCallback;
    if (cc)
        cc(0, e);
    func_80094310();
    return 1;
}

static inline int is_read(uint32_t c) {
    if (c == 1 || c - 4 <= 1 || c == 0xE)
        return 1;
    return c == SDA(0x7E24);
}

void func_80094860(uint32_t intType) {   // cbForStateBusy
    if (intType == 0x10) {
        BLK(executing, 0xC) = 0xFFFFFFFFu;
        func_80095E74(0x01234568u);
        func_80095424();
        func_8009349C(0);
        return;
    }
    if (CurrCommand == 3 || CurrCommand == 0xF) {
        if (intType & 2) {
            BLK(executing, 0xC) = 0xFFFFFFFFu;
            func_80095E74(0x01234567u);
            func_80096BF8(0x8009349Cu);
            return;
        }
        NumInternalRetry = 0;
        if (CurrCommand == 0xF)
            ResetRequired = 1;
        if (cancel_now(1, 7))
            return;
        BLK(executing, 0xC) = 7;
        func_80096B28(0x8009422Cu);
        return;
    }
    if (is_read(CurrCommand)) {
        uint32_t e = executing;
        BLK(e, 0x20) = BLK(e, 0x20) + (BLK(e, 0x1C) - DI(0x18));
    }
    if (intType & 8) {
        uint32_t e = executing;
        Canceling = 0;
        executing = DUMMY;
        BLK(e, 0xC) = 10;
        DVDCallback cb = (DVDCallback)BLK(e, 0x28);
        if (cb)
            cb(-3, e);
        DVDCallback cc = (DVDCallback)CancelCallback;
        if (cc)
            cc(0, e);
        func_80094310();
        return;
    }
    if (intType & 1) {
        NumInternalRetry = 0;
        if (cancel_now(1, 0))
            return;
        if (is_read(CurrCommand)) {
            uint32_t e = executing;
            if (BLK(e, 0x20) != BLK(e, 0x14)) {
                func_80094540(e);
                return;
            }
            finish(1);
            return;
        }
        uint32_t c = CurrCommand;
        const volatile uint32_t *tab = (const volatile uint32_t *)0x80186368u;
        if (c - 9 <= 3 || c == tab[0] || c == tab[1] || c == tab[2]) {
            uint32_t result = (CurrCommand == 0xB || CurrCommand == 0xA) ? *(volatile uint32_t *)0xCC006020u << 2 : DI(0x20);
            uint32_t e = executing;
            executing = TMP + 0x40;
            BLK(e, 0xC) = 0;
            DVDCallback cb = (DVDCallback)BLK(e, 0x28);
            if (cb)
                cb((int)result, e);
            func_80094310();
            return;
        }
        if (CurrCommand == 6) {
            uint32_t e = executing;
            if (BLK(e, 0x1C) == 0) {
                if (*(volatile uint32_t *)0xCC006020u & 1) {
                    executing = TMP + 0x40;
                    BLK(e, 0xC) = 9;
                    DVDCallback cb = (DVDCallback)BLK(e, 0x28);
                    if (cb)
                        cb(-2, e);
                    func_80094310();
                    return;
                }
                AutoFinishing = 0;
                BLK(e, 0x1C) = 1;
                func_80096DAC(0, BLK(executing, 0x14), BLK(executing, 0x10), CB);
                return;
            }
            executing = TMP + 0x40;
            BLK(e, 0xC) = 0;
            DVDCallback cb = (DVDCallback)BLK(e, 0x28);
            if (cb)
                cb(0, e);
            func_80094310();
            return;
        }
        uint32_t e = executing;
        executing = TMP + 0x40;
        BLK(e, 0xC) = 0;
        DVDCallback cb = (DVDCallback)BLK(e, 0x28);
        if (cb)
            cb(0, e);
        func_80094310();
        return;
    }
    if (CurrCommand == 0xE) {
        BLK(executing, 0xC) = 0xFFFFFFFFu;
        func_80095E74(0x01234567u);
        func_80096BF8(0x8009349Cu);
        return;
    }
    if ((CurrCommand == 1 || CurrCommand == 4 || CurrCommand == 5 || CurrCommand == 0xE) &&
        BLK(executing, 0x20) == BLK(executing, 0x14)) {
        if (cancel_now(1, 0))
            return;
        finish(1);
        return;
    }
    func_80096C84(0x80093658u);
}
}
