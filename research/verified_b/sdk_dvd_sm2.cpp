// Dolphin SDK dvd.c state machine, part 2 (0x80093C4C..0x8009430C): the disk-ID re-check states (audio buffer
// configuration for the streaming flag of the current disk, re-reading the BB2 / FST after a disk change), the
// cover-closed sequence (reset, wait 1150 ms with an alarm, re-read the disk ID; boot / disk-ID commands are failed
// with -4 instead), and the motor-stopped / wait-for-cover states with their callbacks.
#include <stdint.h>

#define SDA(off) (*(volatile uint32_t *)(0x802613A0u - (off)))
#define executing SDA(0x78E0)
#define bootInfo SDA(0x78D8)
#define currID SDA(0x78DC)
#define CurrCommand SDA(0x78C4)
#define Canceling SDA(0x78C0)
#define CancelCallback SDA(0x78BC)
#define ResumeFromHere SDA(0x78B8)
#define NumInternalRetry SDA(0x78AC)
#define LastState SDA(0x788C)
#define DUMMY 0x801EF420u
#define TMP 0x801EF3E0u
#define BLK(b, off) (*(volatile uint32_t *)((uint32_t)(b) + (off)))
#define DI(off) (*(volatile uint32_t *)(0xCC006000u + (off)))

typedef void (*DVDCallback)(int result, uint32_t block);

extern "C" {
int func_80096ED0(int enable, uint32_t size, uint32_t cb);   // DVDLowAudioBufferConfig
void func_80095E74(uint32_t err);                            // __DVDStoreErrorCode
void func_80095424(void);                                    // DVDReset
void func_8009349C(uint32_t intType);                        // cbForStateError
int func_80096C84(uint32_t cb);                              // DVDLowRequestError
int func_80096BF8(uint32_t cb);                              // DVDLowStopMotor
int func_800967FC(uint32_t addr, uint32_t len, uint32_t off, uint32_t cb);   // DVDLowRead
void func_80094310(void);                                    // stateReady
void func_80094540(uint32_t block);                          // stateBusy
void func_8008AA34(uint32_t file, int line, uint32_t fmt, ...);   // OSPanic
void func_80089CF4(uint32_t addr, uint32_t len);             // DCInvalidateRange
void func_80095B60(void);                                    // __DVDClearWaitingQueue
void func_80089018(uint32_t alarm);                          // OSCreateAlarm
void func_80089278(uint32_t alarm, uint64_t ticks, uint32_t h);   // OSSetAlarm
int func_80096B54(uint32_t addr, uint32_t cb);               // DVDLowReadDiskID
void func_80093B6C(void);                                    // stateCheckID
int func_80096B28(uint32_t cb);                              // DVDLowWaitCoverClose
void func_80094204(void);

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

static inline int check_cancel(uint32_t resume) {
    if (Canceling == 0)
        return 0;
    uint32_t b = executing;
    ResumeFromHere = resume;
    Canceling = 0;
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

void func_80093C4C(uint32_t block) {   // stateCheckID3
    func_80096ED0(*(volatile uint8_t *)(currID + 8), 0xA, 0x80093F58u);
}

void func_80093C80(uint32_t block) {   // stateCheckID2a
    func_80096ED0(*(volatile uint8_t *)(currID + 8), 0xA, 0x80093CB4u);
}

void func_80093D28(uint32_t block) {   // stateCheckID2
    func_800967FC(TMP, 0x20, 0x420, 0x80093E74u);
}

void func_80093CB4(uint32_t intType) {   // cbForStateCheckID2a
    if (intType == 0x10) {
        timeout_fatal();
        return;
    }
    if (intType & 1) {
        NumInternalRetry = 0;
        func_80093D28(executing);
    } else {
        func_80096C84(0x80093658u);
    }
}

void func_80093D60(uint32_t intType) {   // cbForStateCheckID1
    if (intType == 0x10) {
        timeout_fatal();
        return;
    }
    if (intType & 2) {
        stop_fatal(0x01234567u);
        return;
    }
    NumInternalRetry = 0;
    if (check_cancel(1))
        return;
    BLK(executing, 0xC) = 6;
    func_80094204();
}

void func_80093E74(uint32_t intType) {   // cbForStateCheckID2
    if (intType == 0x10) {
        timeout_fatal();
        return;
    }
    if (intType & 1) {
        LastState = 0x8009337Cu;
        NumInternalRetry = 0;
        if (*(volatile uint32_t *)(bootInfo + 0x3C) < *(volatile uint32_t *)(TMP + 8))
            func_8008AA34(0x80259574u, 0x28A, 0x801862F4u);
        func_800967FC(*(volatile uint32_t *)(bootInfo + 0x38), (*(volatile uint32_t *)(TMP + 8) + 0x1F) & ~0x1Fu,
                      *(volatile uint32_t *)(TMP + 4), 0x80093410u);
    } else {
        func_80096C84(0x80093658u);
    }
}

void func_80093F58(uint32_t intType) {   // cbForStateCheckID3
    if (intType == 0x10) {
        timeout_fatal();
        return;
    }
    if (intType & 1) {
        NumInternalRetry = 0;
        if (check_cancel(0))
            return;
        BLK(executing, 0xC) = 1;
        func_80094540(executing);
    } else {
        func_80096C84(0x80093658u);
    }
}

void func_80094164(uint32_t block) {   // stateCoverClosed_CMD
    func_80096B54(TMP + 0x20, 0x80094194u);
}

void func_80094054(uint32_t alarm, void *ctx) {   // AlarmHandler
    func_80095424();
    func_80089CF4(TMP + 0x20, 0x20);
    LastState = 0x80094164u;
    func_80094164(executing);
}

static inline void cover_closed(void) {
    uint32_t cmd = CurrCommand;
    if (cmd == 0xD || (int)cmd == 4 || (int)cmd == 5 || cmd == 0xF) {
        func_80095B60();
        uint32_t b = executing;
        executing = TMP + 0x40;
        DVDCallback cb = (DVDCallback)BLK(b, 0x28);
        if (cb)
            cb(-4, b);
        func_80094310();
    } else {
        func_80095424();
        func_80089018(TMP + 0x70);
        uint32_t ticks = ((uint32_t)(((uint64_t)0x10624DD3u * (*(volatile uint32_t *)0x800000F8u >> 2)) >> 32) >> 6) * 0x47E;
        func_80089278(TMP + 0x70, ticks, 0x80094054u);
    }
}

void func_80094098(void) { cover_closed(); }   // stateCoverClosed

void func_80094194(uint32_t intType) {   // cbForStateCoverClosed
    if (intType == 0x10) {
        timeout_fatal();
        return;
    }
    if (intType & 1) {
        NumInternalRetry = 0;
        func_80093B6C();
    } else {
        func_80096C84(0x80093658u);
    }
}

void func_80094204(void) { func_80096B28(0x8009422Cu); }   // stateMotorStopped

void func_8009422C(uint32_t intType) {   // cbForStateMotorStopped
    DI(4) = 0;
    BLK(executing, 0xC) = 3;
    cover_closed();
}
}
