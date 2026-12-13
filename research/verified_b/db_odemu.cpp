// Dolphin OdemuExi2 debugger link (0x800AB32C..0x800AB9D0): DBGHandler, DBInitComm, DBInitInterrupts, DBQueryData, DBRead, DBWrite,
// DBOpen, DBClose. Transfers go through the library's own EXI2 helpers (DBGEXIImm/Sync/Select/Deselect).
#include <stdint.h>
extern "C" {

typedef void (*MTRCallbackType)(int);

int func_8008B060(void);                                               // OSDisableInterrupts
int func_8008B088(int);                                                // OSRestoreInterrupts
void func_8008254C(const char *fmt, ...);                              // OSReport
int func_800AB9D0(void *buf, int32_t len, uint32_t mode, int unused);  // DBGEXIImm
int func_800ABC14(void);                                               // DBGEXISync
int func_800ABE58(uint32_t freq);                                      // DBGEXISelect
int func_800ABED8(void);                                               // DBGEXIDeselect
void func_800ABFD0(void);                                              // DBGEXIInit
void func_800ABDEC(void *handler);                                     // __DBSetPIHandler
void func_800ABF90(void);                                              // __DBEnablePIInterrupt

#define SDA(off) (0x802613A0u - (off))
#define RecvFlagPtr (*(volatile uint8_t **)SDA(0x7D00))                // -> receive flag
#define MTRCallback (*(MTRCallbackType *)SDA(0x7658))
#define SendCount (*(int32_t *)SDA(0x765C))
#define PI_INTSR (*(volatile uint32_t *)0xCC003000u)
#define MSG_SELECT_FAIL ((const char *)0x80188328u)

void func_800AB32C(void) {                                             // DBGHandler
    *RecvFlagPtr = 1;
    if (MTRCallback) MTRCallback(0);
}

void func_800AB36C(volatile uint8_t **inputFlagPtr, MTRCallbackType callback) {   // DBInitComm
    uint32_t cmd;
    uint32_t v1 = 0x01000003;
    uint32_t v2 = 0;
    int enabled;
    int r;

    *inputFlagPtr = RecvFlagPtr;
    enabled = func_8008B060();
    MTRCallback = callback;
    func_8008B088(enabled);
    func_800ABFD0();
    r = 0;
    while (r == 0) r = func_800ABE58(5);
    cmd = 0x80000000;
    func_800AB9D0(&cmd, 2, 1, 0);
    func_800ABC14();
    func_800AB9D0(&v1, 4, 1, 0);
    func_800ABC14();
    func_800AB9D0(&v2, 4, 1, 0);
    func_800ABC14();
    func_800ABED8();
}

void func_800AB428(void) {                                             // DBInitInterrupts
    func_800ABDEC((void *)0x800AB32Cu);
    func_800ABF90();
}

uint32_t func_800AB454(void) {                                         // DBQueryData
    uint32_t cmd;
    uint32_t reply;
    uint32_t status;
    int r;

    if (!(PI_INTSR & 0x1000) && *RecvFlagPtr == 0) {
        status = 0;
        return status;
    }
    if (SendCount == 0) {
        r = 0;
        while (r == 0) r = func_800ABE58(5);
        if (r == 0) {
            func_8008254C(MSG_SELECT_FAIL);
        } else {
            SendCount = 1;
            cmd = 0;
            func_800AB9D0(&cmd, 2, 1, 0);
            func_800ABC14();
            func_800AB9D0(&reply, 2, 0, 0);
            func_800ABC14();
        }
    }
    func_800AB9D0(&status, 4, 0, 0);
    func_800ABC14();
    if (*RecvFlagPtr == 0) {
        uint32_t v = PI_INTSR;
        *RecvFlagPtr = 1;
        PI_INTSR = v & 0x1000;
    }
    return status;
}

int func_800AB55C(uint8_t *buf, int32_t size) {                        // DBRead
    uint32_t cmd;
    uint32_t reply;
    uint32_t word;
    int ok;
    uint32_t pos;
    uint32_t n;
    uint32_t last;
    int32_t tail;
    uint32_t tailLen;
    int32_t cnt;
    int32_t j;

    if (SendCount != 0) {
        ok = 1;
    } else {
        int r = 0;
        while (r == 0) r = func_800ABE58(5);
        ok = r;
        if (r == 0) {
            func_8008254C(MSG_SELECT_FAIL);
            ok = 0;
        } else {
            SendCount = 1;
            cmd = 0;
            func_800AB9D0(&cmd, 2, 1, 0);
            func_800ABC14();
            func_800AB9D0(&reply, 2, 0, 0);
            func_800ABC14();
        }
    }
    if (!ok) return 1;

    last = ((uint32_t)size >> 2) + ((size & 3) ? 1 : 0) - 1;
    tail = size % 4;
    tailLen = (size & 3) + (size & 1);
    for (pos = 0, n = 0; pos < (uint32_t)size; n++, pos += 4) {
        func_800AB9D0(&word, n < last ? 4 : (tailLen == 2 ? 2 : 4), 0, 0);
        func_800ABC14();
        cnt = (uint32_t)size - pos >= 4 ? 4 : tail;
        for (j = 0; j < cnt; j++) buf[pos + j] = (uint8_t)(word >> ((3 - j) * 8));
    }
    func_800ABED8();
    SendCount = 0;
    *RecvFlagPtr = 0;
    return 0;
}

int func_800AB818(const uint8_t *buf, uint32_t size) {                 // DBWrite
    uint32_t cmd;
    uint32_t ack;
    uint32_t n;
    uint32_t i;
    int r;

    r = 0;
    while (r == 0) r = func_800ABE58(5);
    if (r == 0) return 1;
    cmd = 0x80000000;
    func_800AB9D0(&cmd, 2, 1, 0);
    func_800ABC14();
    func_800AB9D0(&size, 4, 1, 0);
    func_800ABC14();
    n = (size >> 2) + ((size & 3) ? 1 : 0);
    for (i = 0; i < n; i++) {
        const uint8_t *p = buf;
        buf += 4;
        func_800AB9D0((void *)p, i < n - 1 ? 4 : (((size & 3) + (size & 1)) == 2 ? 2 : 4), 1, 0);
        func_800ABC14();
    }
    func_800ABED8();

    r = 0;
    while (r == 0) r = func_800ABE58(5);
    if (r == 0) return 1;
    cmd = 0x10000;
    func_800AB9D0(&cmd, 2, 1, 0);
    func_800ABC14();
    func_800AB9D0(&ack, 2, 0, 0);
    func_800ABC14();
    do {
        func_800AB9D0(&ack, 2, 0, 0);
        func_800ABC14();
    } while (!((ack >> 16) & 1));
    func_800ABED8();
    return 0;
}

void func_800AB9C8(void) {}                                            // DBOpen
void func_800AB9CC(void) {}                                            // DBClose
}
