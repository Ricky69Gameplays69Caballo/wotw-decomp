// Dolphin CARD CARDCheck.c: VerifyFAT (0x8009F3F8, func_8009F3F8).
#include <stdint.h>
extern "C" {

void *func_800827D0(void *dst, const void *src, uint32_t n);   // memcpy

int32_t func_8009F3F8(uint8_t *card, int *outCurrent) {
    uint16_t *fat[2];
    uint16_t *fatp;
    uint16_t nBlock;
    uint16_t cFree;
    int i, k;
    int errors = 0;
    int current = 0;

    for (i = 0; i < 2; i++) {
        uint16_t checkSum = 0, checkSumInv = 0;
        fatp = fat[i] = (uint16_t *)(*(uint8_t **)(card + 0x80) + (3 + i) * 0x2000);
        for (k = 0; k < 0x1FFC / 2; k++) {                       // __CARDCheckSum(&fatp[2], 0x1FFC, ...), inlined
            uint16_t v = fatp[2 + k];
            checkSum += v;
            checkSumInv += (uint16_t)~v;
        }
        if (checkSum == 0xFFFF) checkSum = 0;
        if (checkSumInv == 0xFFFF) checkSumInv = 0;
        if (fatp[0] != checkSum || fatp[1] != checkSumInv) {
            *(uint16_t **)(card + 0x88) = 0;                       // card->currentFat
            current = i;
            ++errors;
            continue;
        }
        cFree = 0;
        for (nBlock = 5; nBlock < *(uint16_t *)(card + 0x10); nBlock++) {   // card->cBlock
            if (fatp[nBlock] == 0) cFree++;
        }
        if (cFree != fatp[3]) {
            *(uint16_t **)(card + 0x88) = 0;
            current = i;
            ++errors;
        }
    }
    if (errors == 0) {
        if (*(uint16_t **)(card + 0x88) == 0) {
            current = (((int16_t)fat[0][2] - (int16_t)fat[1][2]) < 0) ? 0 : 1;
            *(uint16_t **)(card + 0x88) = fat[current];
            func_800827D0(fat[current], fat[current ^ 1], 0x2000);
        } else {
            current = (*(uint16_t **)(card + 0x88) == fat[0]) ? 0 : 1;
        }
    }
    if (outCurrent) *outCurrent = current;
    return errors;
}
}
