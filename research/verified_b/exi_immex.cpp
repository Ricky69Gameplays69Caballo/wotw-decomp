// Dolphin EXI: EXIImmEx (0x8008F248).
#include <stdint.h>
extern "C" {
int func_8008EFEC(int chan, void *buf, int len, uint32_t type, void *callback);   // EXIImm
int func_8008F3D4(int chan);                                                       // EXISync

int EXIImmEx(int chan, void *buf, int len, uint32_t mode) {
    int xLen;
    while (len) {
        xLen = (len < 4) ? len : 4;
        if (!func_8008EFEC(chan, buf, xLen, mode, 0)) return 0;
        if (!func_8008F3D4(chan)) return 0;
        buf = (uint8_t *)buf + xLen;
        len -= xLen;
    }
    return 1;
}
}
