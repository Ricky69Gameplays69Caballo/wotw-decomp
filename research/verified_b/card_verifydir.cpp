// Dolphin CARD CARDCheck.c: VerifyDir (0x8009F1B8, func_8009F1B8).
#include <stdint.h>
extern "C" {

void *func_800827D0(void *dst, const void *src, uint32_t n);   // memcpy

static inline void CheckSum(const uint8_t *p, int length, uint16_t *checkSum, uint16_t *checkSumInv) {   // __CARDCheckSum, inlined
    uint16_t c = 0, ci = 0;
    int i;
    for (i = 0; i < length / 2; i++) {
        uint16_t v = ((const uint16_t *)p)[i];
        c += v;
        ci += (uint16_t)~v;
    }
    if (c == 0xFFFF) c = 0;
    if (ci == 0xFFFF) ci = 0;
    *checkSum = c;
    *checkSumInv = ci;
}

int32_t func_8009F1B8(uint8_t *card, int *outCurrent) {
    uint8_t *dir[2];
    uint8_t *check[2];
    uint16_t checkSum, checkSumInv;
    int i;
    int errors = 0;
    int current = 0;

    for (i = 0; i < 2; i++) {
        dir[i] = *(uint8_t **)(card + 0x80) + (1 + i) * 0x2000;
        check[i] = dir[i] + 0x1FC0;                          // CARDGetDirCheck
        CheckSum(dir[i], 0x2000 - 4, &checkSum, &checkSumInv);
        if (*(uint16_t *)(check[i] + 0x3C) != checkSum || *(uint16_t *)(check[i] + 0x3E) != checkSumInv) {
            *(uint8_t **)(card + 0x84) = 0;                   // card->currentDir
            current = i;
            ++errors;
        }
    }
    if (errors == 0) {
        if (*(uint8_t **)(card + 0x84) == 0) {
            current = ((*(int16_t *)(check[0] + 0x3A) - *(int16_t *)(check[1] + 0x3A)) < 0) ? 0 : 1;
            *(uint8_t **)(card + 0x84) = dir[current];
            func_800827D0(dir[current], dir[current ^ 1], 0x2000);
        } else {
            current = (*(uint8_t **)(card + 0x84) == dir[0]) ? 0 : 1;
        }
    }
    if (outCurrent) *outCurrent = current;
    return errors;
}
}
