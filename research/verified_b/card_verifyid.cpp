// Dolphin CARD CARDCheck.c: VerifyID (0x8009EF34, func_8009EF34).
#include <stdint.h>
extern "C" {
typedef int64_t OSTime;

uint8_t *func_8008C69C(void);       // __OSLockSramEx
int func_8008CA58(int);             // __OSUnlockSramEx
uint16_t func_8009E36C(void);       // __CARDGetFontEncode

#define __CARDBlock 0x801EF950u

int32_t func_8009EF34(uint8_t *card) {
    uint8_t *id = *(uint8_t **)(card + 0x80);           // card->workArea (CARDID)
    uint16_t checksum = 0, checksumInv = 0;
    uint8_t *sramEx;
    OSTime rand;
    int i;
    int chan;

    if (*(uint16_t *)(id + 0x20) != 0 || *(uint16_t *)(id + 0x22) != *(uint16_t *)(card + 8)) return -6;
    for (i = 0; i < 0x1FC / 2; i++) {                    // __CARDCheckSum, inlined
        uint16_t v = ((uint16_t *)id)[i];
        checksum += v;
        checksumInv += (uint16_t)~v;
    }
    if (checksum == 0xFFFF) checksum = 0;
    if (checksumInv == 0xFFFF) checksumInv = 0;
    if (*(uint16_t *)(id + 0x1FC) != checksum || *(uint16_t *)(id + 0x1FE) != checksumInv) return -6;

    rand = ((OSTime)*(uint32_t *)(id + 0xC) << 32) | *(uint32_t *)(id + 0x10);
    sramEx = func_8008C69C();
    chan = (int)((int32_t)((uint32_t)card - __CARDBlock) / 0x110);
    for (i = 0; i < 12; i++) {
        rand = (rand * 1103515245 + 12345) >> 16;
        if (id[i] != (uint8_t)(sramEx[chan * 12 + i] + (uint32_t)rand)) {
            func_8008CA58(0);
            return -6;
        }
        rand = ((rand * 1103515245 + 12345) >> 16) & 0x7FFF;
    }
    func_8008CA58(0);
    if (*(uint16_t *)(id + 0x24) != func_8009E36C()) return -13;
    return 0;
}
}
