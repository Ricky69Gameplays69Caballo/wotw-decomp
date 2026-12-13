// Dolphin EXIUart.c: WriteUARTN (0x80090C8C, func_80090C8C) - send text to the development-kit UART over EXI.
#include <stdint.h>
extern "C" {

int func_8008B060(void);                                       // OSDisableInterrupts
int func_8008B088(int);                                        // OSRestoreInterrupts
int func_80090314(int chan, int dev, void *cb);                // EXILock
int func_80090408(int chan);                                   // EXIUnlock
int func_8008FB54(int chan, int dev, int freq);                // EXISelect
int func_8008FC80(int chan);                                   // EXIDeselect
int func_8008EFEC(int chan, void *buf, int len, int type, void *cb);   // EXIImm
int func_8008F3D4(int chan);                                   // EXISync

#define Enabled (*reinterpret_cast<uint32_t *>(0x802613A0u - 0x7928u))
#define Chan (*reinterpret_cast<int32_t *>(0x802613A0u - 0x7930u))
#define Dev (*reinterpret_cast<int32_t *>(0x802613A0u - 0x792Cu))

static int QueueLength(void) {
    uint32_t cmd;
    if (!func_8008FB54(Chan, Dev, 3)) return -1;
    cmd = 0x20010000;
    func_8008EFEC(Chan, &cmd, 4, 1, 0);
    func_8008F3D4(Chan);
    func_8008EFEC(Chan, &cmd, 1, 0, 0);
    func_8008F3D4(Chan);
    func_8008FC80(Chan);
    return 16 - (int)(cmd >> 24);
}

int func_80090C8C(void *buf, uint32_t len) {
    int enabled;
    int error;
    int qLen;
    int32_t xLen;
    uint8_t *p;
    uint32_t cmd;

    if (Enabled != 0xA5FF005Au) return 2;
    enabled = func_8008B060();
    if (!func_80090314(Chan, Dev, 0)) {
        func_8008B088(enabled);
        return 0;
    }
    for (p = (uint8_t *)buf; (uint32_t)(p - (uint8_t *)buf) < len; p++) {
        if (*p == '\n') *p = '\r';
    }
    cmd = 0xA0010000;
    error = 0;
    while (len) {
        qLen = QueueLength();
        if (qLen < 0) {
            error = 3;
            break;
        }
        if (qLen < 12 && (uint32_t)qLen < len) continue;
        if (!func_8008FB54(Chan, Dev, 3)) {
            error = 3;
            break;
        }
        func_8008EFEC(Chan, &cmd, 4, 1, 0);
        func_8008F3D4(Chan);
        while (qLen && len) {
            if (qLen < 4 && (uint32_t)qLen < len) break;
            xLen = (len < 4) ? (int32_t)len : 4;
            func_8008EFEC(Chan, buf, xLen, 1, 0);
            buf = (uint8_t *)buf + xLen;
            len -= xLen;
            qLen -= xLen;
            func_8008F3D4(Chan);
        }
        func_8008FC80(Chan);
    }
    func_80090408(Chan);
    func_8008B088(enabled);
    return error;
}
}
