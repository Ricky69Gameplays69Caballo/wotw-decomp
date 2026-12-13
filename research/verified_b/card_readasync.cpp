// Dolphin CARD CARDRead.c: CARDReadAsync (0x800A1AEC, func_800A1AEC).
#include <stdint.h>
extern "C" {

typedef void (*CARDCallback)(int32_t chan, int32_t result);

struct CARDFileInfo {
    int32_t chan;      // +0x00
    int32_t fileNo;    // +0x04
    int32_t offset;    // +0x08
    int32_t length;    // +0x0C
    uint16_t iBlock;   // +0x10
};

int32_t func_800A1804(CARDFileInfo *fileInfo, int32_t length, int32_t offset, uint8_t **pcard);   // __CARDSeek
uint8_t *func_8009EB20(uint8_t *card);                    // __CARDGetDirBlock
int32_t func_800A114C(uint8_t *card, uint8_t *ent);       // __CARDAccess
int32_t func_8009E464(uint8_t *card, int32_t result);     // __CARDPutControlBlock
void func_80089CF4(void *addr, uint32_t len);             // DCInvalidateRange
int32_t func_800A3998(int32_t chan, uint32_t addr, int32_t length, void *dst, void *cb);   // __CARDRead

int32_t func_800A1AEC(CARDFileInfo *fileInfo, void *buf, int32_t length, int32_t offset, CARDCallback callback) {
    uint8_t *card;
    uint8_t *ent;
    int32_t result;
    int32_t sectorSize;

    if ((offset & 0x1FF) != 0 || (length & 0x1FF) != 0) return -128;   // CARD_SEG_SIZE alignment
    result = func_800A1804(fileInfo, length, offset, &card);
    if (result < 0) return result;

    ent = func_8009EB20(card) + fileInfo->fileNo * 0x40;
    result = func_800A114C(card, ent);
    if (result < 0) return func_8009E464(card, result);

    func_80089CF4(buf, (uint32_t)length);
    *(CARDCallback *)(card + 0xD0) = callback ? callback : (CARDCallback)0x8009D480u;

    sectorSize = *(int32_t *)(card + 0xC);
    offset = fileInfo->offset & (sectorSize - 1);
    length = length < sectorSize - offset ? length : sectorSize - offset;
    result = func_800A3998(fileInfo->chan, sectorSize * fileInfo->iBlock + offset, length, buf, (void *)0x800A19BCu);   // ReadCallback
    if (result < 0) func_8009E464(card, result);
    return result;
}
}
