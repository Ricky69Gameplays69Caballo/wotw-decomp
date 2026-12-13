// Dolphin SDK dvd.c state machine, part 1 (0x800932B0..0x80093C48): DVDInit, stateReadingFST and its callback,
// cbForStateError (fatal: report to the block and any pending cancel), stateTimeout, stateGettingError,
// CategorizeError (drive error -> 0 report, 1 fatal, 2 retry, 3 retry the command; counts internal retries),
// cbForStateGettingError (dispatches on the error / drive status: motor stopped, cover open, no disk, fatal),
// cbForUnrecoveredError / ...Retry, stateGoToRetry / cbForStateGoToRetry and stateCheckID (compares the disk ID
// the game expects with the one just read). The repeated timeout tail (block state -1, error 0x01234568, reset,
// fatal) and the "cancel requested while recovering" tail are written as helpers.
#include <stdint.h>

#define SDA(off) (*(volatile uint32_t *)(0x802613A0u - (off)))
#define DVDInitialized SDA(0x7898)
#define executing SDA(0x78E0)
#define bootInfo SDA(0x78D8)
#define currID SDA(0x78DC)
#define FatalErrorFlag SDA(0x78C8)
#define CurrCommand SDA(0x78C4)
#define Canceling SDA(0x78C0)
#define CancelCallback SDA(0x78BC)
#define ResumeFromHere SDA(0x78B8)
#define LastError SDA(0x78B0)
#define NumInternalRetry SDA(0x78AC)
#define ResetRequired SDA(0x78A8)
#define LastState SDA(0x788C)
#define DUMMY 0x801EF420u
#define TMP 0x801EF3E0u
#define BLK(b, off) (*(volatile uint32_t *)((uint32_t)(b) + (off)))
#define DI(off) (*(volatile uint32_t *)(0xCC006000u + (off)))

typedef void (*DVDCallback)(int result, uint32_t block);

extern "C" {
void func_80088F94(uint32_t version);           // OSRegisterVersion
void func_800929F0(void);                       // __DVDFSInit
void func_80095B60(void);                       // __DVDClearWaitingQueue
void func_80096258(void);                       // __DVDInitWA
void func_8008B0AC(int intr, uint32_t handler); // __OSSetInterruptHandler
void func_8008B4B0(uint32_t mask);              // __OSUnmaskInterrupts
void func_8008CFE8(uint32_t queue);             // OSInitThreadQueue
void func_8008A9B4(uint32_t fmt, ...);          // OSReport
void func_800960F0(void);                       // __fstLoad
void func_8008AA34(uint32_t file, int line, uint32_t fmt, ...);   // OSPanic
int func_800967FC(uint32_t addr, uint32_t len, uint32_t off, uint32_t cb);   // DVDLowRead
void func_80094310(void);                       // stateReady
void func_80095FE8(void);                       // __DVDPrintFatalMessage
void func_80095E74(uint32_t err);               // __DVDStoreErrorCode
void func_80095424(void);                       // DVDReset
int func_80096C84(uint32_t cb);                 // DVDLowRequestError
int func_80096BF8(uint32_t cb);                 // DVDLowStopMotor
int func_80096A94(uint32_t off, uint32_t cb);   // DVDLowSeek
void func_80094204(void);                       // stateMotorStopped
void func_80094098(void);                       // stateCoverClosed
int func_80095EF0(uint32_t a, uint32_t b);      // DVDCompareDiskID
void func_800827D0(uint32_t dst, uint32_t src, uint32_t n);   // memcpy
int func_800C91D4(uint32_t a, uint32_t b, uint32_t n);        // memcmp
void func_80089CF4(uint32_t addr, uint32_t len);              // DCInvalidateRange
void func_80093C80(uint32_t block);             // stateCheckID2
void func_80093C4C(uint32_t block);             // stateCheckID3

void func_8009349C(uint32_t intType);
void func_800939EC(void);

void func_800932B0(void) {   // DVDInit
    if (DVDInitialized != 0)
        return;
    func_80088F94(SDA(0x7E38));
    DVDInitialized = 1;
    func_800929F0();
    func_80095B60();
    func_80096258();
    bootInfo = 0x80000000u;
    currID = 0x80000000u;
    func_8008B0AC(0x15, 0x80096298u);
    func_8008B4B0(0x400);
    func_8008CFE8(0x80259AB8u);
    DI(0) = 0x2A;
    DI(4) = 0;
    uint32_t magic = *(volatile uint32_t *)(bootInfo + 0x20);
    if (magic == 0xE5207C22u) {
        func_8008A9B4(0x801862E8u);
        func_800960F0();
    } else if (magic != 0x0D15EA5Eu) {
        SDA(0x789C) = 1;
    }
}

void func_8009337C(void) {   // stateReadingFST
    LastState = 0x8009337Cu;
    if (*(volatile uint32_t *)(bootInfo + 0x3C) < *(volatile uint32_t *)(TMP + 8))
        func_8008AA34(0x80259574u, 0x28A, 0x801862F4u);
    func_800967FC(*(volatile uint32_t *)(bootInfo + 0x38), (*(volatile uint32_t *)(TMP + 8) + 0x1F) & ~0x1Fu,
                  *(volatile uint32_t *)(TMP + 4), 0x80093410u);
}

static inline void timeout_fatal(void) {
    BLK(executing, 0xC) = 0xFFFFFFFFu;
    func_80095E74(0x01234568u);
    func_80095424();
    func_8009349C(0);
}

static inline void stop_fatal(uint32_t err) {
    BLK(executing, 0xC) = 0xFFFFFFFFu;
    func_80095E74(err);
    func_80096BF8(0x8009349Cu);
}

void func_80093548(void) {   // stateTimeout
    func_80095E74(0x01234568u);
    func_80095424();
    func_8009349C(0);
}

void func_8009357C(void) { func_80096C84(0x80093658u); }   // stateGettingError

void func_80093410(uint32_t intType) {   // cbForStateReadingFST
    if (intType == 0x10) {
        BLK(executing, 0xC) = 0xFFFFFFFFu;
        func_80093548();
        return;
    }
    if (intType & 1) {
        NumInternalRetry = 0;
        func_800929F0();
        uint32_t b = executing;
        executing = DUMMY;
        BLK(b, 0xC) = 0;
        DVDCallback cb = (DVDCallback)BLK(b, 0x28);
        if (cb)
            cb(0, b);
        func_80094310();
    } else {
        func_8009357C();
    }
}

void func_8009349C(uint32_t intType) {   // cbForStateError
    if (intType == 0x10) {
        BLK(executing, 0xC) = 0xFFFFFFFFu;
        func_80093548();
        return;
    }
    func_80095FE8();
    uint32_t b = executing;
    executing = DUMMY;
    FatalErrorFlag = 1;
    DVDCallback cb = (DVDCallback)BLK(b, 0x28);
    if (cb)
        cb(-1, b);
    if (Canceling != 0) {
        DVDCallback cc = (DVDCallback)CancelCallback;
        Canceling = 0;
        if (cc)
            cc(0, b);
    }
    func_80094310();
}

uint32_t func_800935A4(uint32_t err) {   // CategorizeError
    if (err == 0x20400) {
        LastError = err;
        return 1;
    }
    uint32_t e = err & 0xFFFFFF;
    if (e == 0x62800 || e == 0x23A00 || e == 0xB5A01)
        return 0;
    NumInternalRetry = NumInternalRetry + 1;
    if (NumInternalRetry == 2) {
        if (e == LastError) {
            LastError = e;
            return 1;
        }
        LastError = e;
        return 2;
    }
    LastError = e;
    if (e == 0x31100 || BLK(executing, 8) == 5)
        return 2;
    return 3;
}

static inline int check_cancel(uint32_t resume) {
    if (Canceling == 0)
        return 0;
    ResumeFromHere = resume;
    Canceling = 0;
    uint32_t b = executing;
    executing = DUMMY;
    BLK(b, 0xC) = 10;
    DVDCallback cb = (DVDCallback)BLK(b, 0x28);
    if (cb)
        cb(-3, b);
    DVDCallback cc = (DVDCallback)CancelCallback;
    if (cc)
        cc(0, b);
    func_80094310();
    return 1;
}

void func_80093658(uint32_t intType) {   // cbForStateGettingError
    if (intType == 0x10) {
        timeout_fatal();
        return;
    }
    if (intType & 2) {
        stop_fatal(0x01234567u);
        return;
    }
    uint32_t err = DI(0x20);
    uint32_t status = err & 0xFF000000u;
    uint32_t r = func_800935A4(err);
    if (r == 1) {
        stop_fatal(err);
        return;
    }
    uint32_t resume;
    if (r - 2 <= 1)
        resume = 0;
    else if (status == 0x01000000u)
        resume = 4;
    else if (status == 0x02000000u)
        resume = 6;
    else if (status == 0x03000000u)
        resume = 3;
    else
        resume = 5;
    if (check_cancel(resume))
        return;
    if (r == 2) {
        func_80095E74(err);
        func_800939EC();
        return;
    }
    if (r == 3) {
        if ((err & 0xFFFFFF) == 0x31100)
            func_80096A94(BLK(executing, 0x10), 0x800938ECu);
        else
            ((void (*)(uint32_t))LastState)(executing);
        return;
    }
    if (status == 0x01000000u) {
        BLK(executing, 0xC) = 5;
        func_80094204();
    } else if (status == 0x02000000u) {
        BLK(executing, 0xC) = 3;
        func_80094098();
    } else if (status == 0x03000000u) {
        BLK(executing, 0xC) = 4;
        func_80094204();
    } else {
        stop_fatal(0x01234567u);
    }
}

void func_800938EC(uint32_t intType) {   // cbForUnrecoveredError
    if (intType == 0x10) {
        timeout_fatal();
        return;
    }
    if (intType & 1) {
        func_800939EC();
        return;
    }
    func_80096C84(0x80093954u);
}

void func_80093954(uint32_t intType) {   // cbForUnrecoveredErrorRetry
    if (intType == 0x10) {
        timeout_fatal();
        return;
    }
    BLK(executing, 0xC) = 0xFFFFFFFFu;
    if (intType & 2) {
        func_80095E74(0x01234567u);
        func_80096BF8(0x8009349Cu);
    } else {
        func_80095E74(DI(0x20));
        func_80096BF8(0x8009349Cu);
    }
}

void func_800939EC(void) { func_80096BF8(0x80093A14u); }   // stateGoToRetry

void func_80093A14(uint32_t intType) {   // cbForStateGoToRetry
    if (intType == 0x10) {
        timeout_fatal();
        return;
    }
    if (intType & 2) {
        stop_fatal(0x01234567u);
        return;
    }
    NumInternalRetry = 0;
    if (CurrCommand == 4 || CurrCommand == 5 || CurrCommand == 0xD || CurrCommand == 0xF)
        ResetRequired = 1;
    if (Canceling != 0) {
        uint32_t b = executing;
        ResumeFromHere = 2;
        executing = DUMMY;
        Canceling = 0;
        BLK(b, 0xC) = 10;
        DVDCallback cb = (DVDCallback)BLK(b, 0x28);
        if (cb)
            cb(-3, b);
        DVDCallback cc = (DVDCallback)CancelCallback;
        if (cc)
            cc(0, b);
        func_80094310();
        return;
    }
    BLK(executing, 0xC) = 11;
    func_80094204();
}

void func_80093B6C(void) {   // stateCheckID
    if (CurrCommand == 3) {
        if (func_80095EF0(TMP + 0x20, BLK(executing, 0x24)) != 0) {
            func_800827D0(currID, TMP + 0x20, 0x20);
            BLK(executing, 0xC) = 1;
            func_80089CF4(TMP, 0x20);
            LastState = 0x80093C80u;
            func_80093C80(executing);
        } else {
            func_80096BF8(0x80093D60u);
        }
    } else if (func_800C91D4(TMP + 0x20, currID, 0x20) != 0) {
        func_80096BF8(0x80093D60u);
    } else {
        LastState = 0x80093C4Cu;
        func_80093C4C(executing);
    }
}
}
