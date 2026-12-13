// Dolphin CARD: __CARDGetFatBlock (0x8009E71C), __CARDGetDirBlock (0x8009EB20), __CARDCheckSum (0x8009ED84).
#include <stdint.h>
extern "C" {

void *func_8009E71C(uint8_t *card) { return *(void **)(card + 0x88); }     // card->currentFat
void *func_8009EB20(uint8_t *card) { return *(void **)(card + 0x84); }     // card->currentDir

void func_8009ED84(void *ptr, int length, uint16_t *checksum, uint16_t *checksumInv) {
    uint16_t *p;
    int i;
    length /= (int)sizeof(uint16_t);
    *checksumInv = 0;
    *checksum = 0;
    for (i = 0, p = (uint16_t *)ptr; i < length; i++, p++) {
        *checksum += *p;
        *checksumInv += ~*p;
    }
    if (*checksum == 0xFFFF) *checksum = 0;
    if (*checksumInv == 0xFFFF) *checksumInv = 0;
}
}

