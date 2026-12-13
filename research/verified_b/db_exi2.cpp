// Dolphin OdemuExi2 private EXI driver for channel 2: DBGEXIImm (0x800AB9D0, func_800AB9D0).
#include <stdint.h>
extern "C" {

typedef void (*EXICallback)(int32_t chan, void *context);

int func_8008B060(void);                                   // OSDisableInterrupts
int func_8008B088(int);                                    // OSRestoreInterrupts
void func_800ABDAC(int exi, int tc);                       // DBGEXIClearInterrupts
void func_8008B4B0(uint32_t mask);                         // __OSUnmaskInterrupts

struct EXIControl {
    EXICallback exiCallback;   // +0x00
    EXICallback tcCallback;    // +0x04
    EXICallback extCallback;   // +0x08
    volatile uint32_t state;   // +0x0C
    int32_t immLen;            // +0x10
    uint8_t *immBuf;           // +0x14
};

#define Ecb (*(EXIControl **)(0x802613A0u - 0x7CF8u))
#define EXI2_CR (*(volatile uint32_t *)0xCC006834u)
#define EXI2_DATA (*(volatile uint32_t *)0xCC006838u)

int func_800AB9D0(void *buf, int32_t len, uint32_t type, EXICallback callback) {
    int32_t chan = 2;
    int enabled;
    int32_t i;
    uint32_t data;

    enabled = func_8008B060();
    if ((Ecb->state & 3) || !(Ecb->state & 4)) {           // busy, or not selected
        func_8008B088(enabled);
        return 0;
    }
    Ecb->tcCallback = callback;
    if (Ecb->tcCallback) {
        func_800ABDAC(0, 1);
        func_8008B4B0(0x200000u >> (3 * chan));            // OS_INTERRUPTMASK_EXI_0_TC >> (3 * chan)
    }
    Ecb->state |= 2;                                       // EXI_STATE_IMM
    if (type != 0) {                                       // not EXI_READ: load the outgoing bytes big-endian
        data = 0;
        for (i = 0; i < len; i++) data |= ((uint8_t *)buf)[i] << ((3 - i) * 8);
        EXI2_DATA = data;
    }
    Ecb->immBuf = (uint8_t *)buf;
    Ecb->immLen = type != 1 ? len : 0;                     // nothing to copy back for EXI_WRITE
    EXI2_CR = (type << 2) | 1 | ((len - 1) << 4);
    func_8008B088(enabled);
    return 1;
}

void func_800ABC14(void) {                                 // DBGEXISync
    EXIControl *exi = Ecb;
    int enabled;
    int32_t len;
    int32_t i;
    uint32_t data;
    uint8_t *buf;

    while (exi->state & 4) {                               // EXI_STATE_SELECTED
        if (!(EXI2_CR & 1)) {                              // transfer finished
            enabled = func_8008B060();
            if (Ecb->state & 3) {
                if ((Ecb->state & 2) && (len = Ecb->immLen) != 0) {
                    buf = Ecb->immBuf;
                    data = EXI2_DATA;
                    for (i = 0; i < len; i++) *buf++ = (uint8_t)(data >> ((3 - i) * 8));
                }
                Ecb->state &= ~3u;
            }
            func_8008B088(enabled);
            break;
        }
    }
}
}
