// Dolphin AX AXAux.c: __AXProcessAux (0x800CA7FC, func_800CA7FC). Publishes the current aux A / B buffer pointers, hands
// the ready buffers (L, R, S; plus the extra surround block in Dolby Pro Logic II mode) to the aux callbacks with cache
// maintenance around them, then rotates the triple-buffer indices.
#include <stdint.h>
extern "C" {

typedef void (*AXAuxCallback)(void *data, uint32_t context);

void func_80089CF4(void *addr, uint32_t len);   // DCInvalidateRange
void func_80089D80(void *addr, uint32_t len);   // DCFlushRange

#define SDA(off) (*(uint32_t *)(0x802613A0u - (off)))
#define AUXBASE ((uint8_t *)0x80229FA0u)

void func_800CA7FC(void) {
    uint8_t *a = AUXBASE + SDA(0x75B8) * 0x780;
    uint8_t *b = AUXBASE + SDA(0x75B4) * 0x780;

    SDA(0x75C8) = (uint32_t)a;
    SDA(0x75C4) = (uint32_t)b;
    SDA(0x75C0) = (uint32_t)(a + 0x1680);
    SDA(0x75BC) = (uint32_t)(b + 0x1680);
    if (SDA(0x75D8)) {
        if (SDA(0x7590) == 2) {
            uint8_t *p = AUXBASE + SDA(0x75A8) * 0x780;
            uint8_t *buf[4];
            buf[0] = p;
            buf[1] = p + 0x280;
            buf[2] = p + 0x500;
            buf[3] = p + 0x1B80;
            func_80089CF4(buf[0], 0x780);
            func_80089CF4(buf[3], 0x280);
            ((AXAuxCallback)SDA(0x75D8))(buf, SDA(0x75D0));
            func_80089D80(buf[0], 0x780);
            func_80089D80(buf[3], 0x280);
        } else {
            uint8_t *p = AUXBASE + SDA(0x75A8) * 0x780;
            uint8_t *buf[3];
            buf[0] = p;
            buf[1] = p + 0x280;
            buf[2] = p + 0x500;
            func_80089CF4(buf[0], 0x780);
            ((AXAuxCallback)SDA(0x75D8))(buf, SDA(0x75D0));
            func_80089D80(buf[0], 0x780);
        }
    }
    if (SDA(0x75D4) && SDA(0x7590) != 2) {
        uint8_t *p = AUXBASE + SDA(0x75A8) * 0x780 + 0x1680;
        uint8_t *buf[3];
        buf[0] = p;
        buf[1] = p + 0x280;
        buf[2] = p + 0x500;
        func_80089CF4(buf[0], 0x780);
        ((AXAuxCallback)SDA(0x75D4))(buf, SDA(0x75CC));
        func_80089D80(buf[0], 0x780);
    }
    SDA(0x75B8) = (SDA(0x75B8) + 1) % 3;
    SDA(0x75B4) = (SDA(0x75B4) + 1) % 3;
    SDA(0x75A8) = (SDA(0x75A8) + 1) % 3;
    SDA(0x75B0) = (SDA(0x75B0) + 1) & 1;
    SDA(0x75AC) = (SDA(0x75AC) + 1) & 1;
}
}
