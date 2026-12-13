// Dolphin debugger link over EXI2 with mailbox protocol (DebuggerDriver.c, 0x800AC018..0x800AC4E8): DBWrite, DBRead, DBQueryData,
// DBInitInterrupts, DBInitComm, DBGHandler, MWCallback. The EXI2 select/deselect/sync steps are inlined register accesses.
#include <stdint.h>
extern "C" {

typedef void (*MTRCallbackType)(int);
typedef void (*DBGCallbackType)(int16_t interrupt, void *context);

int func_8008B060(void);                                   // OSDisableInterrupts
int func_8008B088(int);                                    // OSRestoreInterrupts
void func_8008B428(uint32_t mask);                         // __OSMaskInterrupts
void func_8008B4B0(uint32_t mask);                         // __OSUnmaskInterrupts
void *func_8008B0AC(int16_t interrupt, void *handler);     // __OSSetInterruptHandler
int func_800AC7F8(void *buf, int32_t len, uint32_t mode);  // DBGEXIImm
int func_800AC594(uint32_t addr, const void *data, uint32_t size);   // DBGWrite
int func_800AC670(uint32_t addr, void *data, uint32_t size);         // DBGRead
int func_800AC4E8(uint32_t *status);                       // DBGReadStatus... mailbox status
int func_800AC74C(uint32_t *mail);                         // DBGReadMailbox

#define SDA(off) (0x802613A0u - (off))
#define SendCount (*(uint8_t *)SDA(0x7CF0))
#define RecvDataLeng (*(uint32_t *)SDA(0x7644))
#define SendMail (*(uint32_t *)SDA(0x7648))
#define EXIInputFlag (*(uint8_t *)SDA(0x763C))
#define pEXIInputFlag (*(uint8_t **)SDA(0x7640))
#define DBGCallback (*(DBGCallbackType *)SDA(0x764C))
#define MTRCallback (*(MTRCallbackType *)SDA(0x7650))

#define EXI2_CPR (*(volatile uint32_t *)0xCC006828u)
#define EXI2_CR (*(volatile uint32_t *)0xCC006834u)
#define PI_INTSR (*(volatile uint32_t *)0xCC003000u)

#define EXI_SELECT() (EXI2_CPR = (EXI2_CPR & 0x405) | 0xC0)
#define EXI_DESELECT() (EXI2_CPR = EXI2_CPR & 0x405)
#define EXI_SYNC() do { } while (EXI2_CR & 1)

static inline int DBGReadStatus(uint32_t *status) {
    uint32_t v;
    int err = 0;
    EXI_SELECT();
    v = 1u << 30;
    err |= !func_800AC7F8(&v, 2, 1);
    EXI_SYNC();
    err |= !func_800AC7F8(status, 4, 0);
    EXI_SYNC();
    EXI_DESELECT();
    return !err;
}

static inline int DBGWriteMailbox(uint32_t mail) {
    uint32_t v;
    int err = 0;
    EXI_SELECT();
    v = (mail & 0x1FFFFFFF) | 0xC0000000;
    err |= !func_800AC7F8(&v, 4, 1);
    EXI_SYNC();
    EXI_DESELECT();
    return !err;
}

int func_800AC018(const void *src, uint32_t size) {        // DBWrite
    uint32_t busyFlag;
    uint32_t addr;
    int enabled;

    enabled = func_8008B060();
    do {
        DBGReadStatus(&busyFlag);
    } while (busyFlag & 2);

    SendCount++;
    addr = ((SendCount & 1) ? 0x1000 : 0) | 0x1C000;
    while (!func_800AC594(addr, src, (size + 3) & ~3u)) ;

    do {
        DBGReadStatus(&busyFlag);
    } while (busyFlag & 2);

    while (!DBGWriteMailbox(0x1F000000 | (SendCount << 16) | size)) ;

    do {
        while (!DBGReadStatus(&busyFlag)) ;
    } while (busyFlag & 2);

    func_8008B088(enabled);
    return 0;
}

int func_800AC278(void *dest, uint32_t size) {             // DBRead
    int enabled = func_8008B060();
    func_800AC670(((SendMail & 0x10000) ? 0x1000 : 0) + 0x1E000, dest, (size + 3) & ~3u);
    RecvDataLeng = 0;
    EXIInputFlag = 0;
    func_8008B088(enabled);
    return 0;
}

uint32_t func_800AC304(void) {                             // DBQueryData
    uint32_t v;
    int enabled;

    EXIInputFlag = 0;
    if (RecvDataLeng == 0) {
        enabled = func_8008B060();
        func_800AC4E8(&v);
        if (v & 1) {
            func_800AC74C(&v);
            v &= 0x1FFFFFFF;
            if ((v & 0x1F000000) == 0x1F000000) {
                SendMail = v;
                RecvDataLeng = v & 0x7FFF;
                EXIInputFlag = 1;
            }
        }
        func_8008B088(enabled);
    }
    return RecvDataLeng;
}

void func_800AC3A0(void) {                                 // DBInitInterrupts
    func_8008B428(0x18000);                                // OS_INTERRUPTMASK_EXI_2_EXI | EXI_2_TC
    func_8008B428(0x40);                                   // OS_INTERRUPTMASK_PI_DEBUG
    DBGCallback = (DBGCallbackType)0x800AC4ACu;            // MWCallback
    func_8008B0AC(0x19, (void *)0x800AC46Cu);              // __OS_INTERRUPT_PI_DEBUG -> DBGHandler
    func_8008B4B0(0x40);
}

void func_800AC3F4(uint8_t **inputFlagPtr, MTRCallbackType callback) {   // DBInitComm
    int enabled = func_8008B060();
    pEXIInputFlag = &EXIInputFlag;
    *inputFlagPtr = pEXIInputFlag;
    MTRCallback = callback;
    func_8008B428(0x18000);
    EXI2_CPR = 0;
    func_8008B088(enabled);
}

void func_800AC46C(int32_t interrupt, void *context) {    // DBGHandler(__OSInterrupt interrupt, OSContext *context)
    PI_INTSR = 0x1000;
    if (DBGCallback) ((void (*)(int32_t, void *))DBGCallback)((int16_t)interrupt, context);
}

void func_800AC4AC(void) {                                 // MWCallback
    EXIInputFlag = 1;
    if (MTRCallback) MTRCallback(0);
}
}
