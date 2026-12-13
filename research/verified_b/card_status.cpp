// Dolphin CARD CARDBios.c: __CARDReadStatus (0x8009D860).
#include <stdint.h>
extern "C" {
int func_8008FB54(int chan, int dev, int freq);                     // EXISelect
int func_8008FC80(int chan);                                        // EXIDeselect
int func_8008EFEC(int chan, void *buf, int len, int type, void *cb);   // EXIImm
int func_8008F3D4(int chan);                                        // EXISync

int32_t __CARDReadStatus(int32_t chan, uint8_t *status) {
    int err;
    uint32_t cmd;
    if (!func_8008FB54(chan, 0, 4)) return -3;            // CARD_RESULT_NOCARD
    cmd = 0x83000000;
    err = 0;
    err |= !func_8008EFEC(chan, &cmd, 2, 1, 0);
    err |= !func_8008F3D4(chan);
    err |= !func_8008EFEC(chan, status, 1, 0, 0);
    err |= !func_8008F3D4(chan);
    err |= !func_8008FC80(chan);
    return err ? -3 : 0;
}
}
