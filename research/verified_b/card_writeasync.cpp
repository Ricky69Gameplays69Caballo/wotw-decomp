// Dolphin CARD CARDWrite.c: CARDWriteAsync (0x800A1E50, func_800A1E50); CARDDelete.c: DeleteCallback (0x800A1F64, func_800A1F64).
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
int32_t func_800A1018(uint8_t *card, uint8_t *ent);       // __CARDIsWritable
int32_t func_8009E464(uint8_t *card, int32_t result);     // __CARDPutControlBlock
void func_80089D50(void *addr, uint32_t len);             // DCStoreRange
int32_t func_8009E1E0(int32_t chan, uint32_t addr, void *cb);   // __CARDEraseSector
int32_t func_8009E9D8(int32_t chan, uint32_t nBlock, CARDCallback cb);   // __CARDFreeBlock

int32_t func_800A1E50(CARDFileInfo *fileInfo, const void *buf, int32_t length, int32_t offset, CARDCallback callback) {
    uint8_t *card;
    uint8_t *ent;
    int32_t result;

    result = func_800A1804(fileInfo, length, offset, &card);
    if (result < 0) return result;
    if ((offset & (*(int32_t *)(card + 0xC) - 1)) != 0 || (length & (*(int32_t *)(card + 0xC) - 1)) != 0)
        return func_8009E464(card, -128);                 // not sector aligned: CARD_RESULT_FATAL_ERROR

    ent = func_8009EB20(card) + fileInfo->fileNo * 0x40;
    result = func_800A1018(card, ent);
    if (result < 0) return func_8009E464(card, result);

    func_80089D50((void *)buf, (uint32_t)length);
    *(CARDCallback *)(card + 0xD0) = callback ? callback : (CARDCallback)0x8009D480u;
    *(const void **)(card + 0xB4) = buf;                  // card->buffer
    result = func_8009E1E0(fileInfo->chan, *(int32_t *)(card + 0xC) * fileInfo->iBlock, (void *)0x800A1DA0u);   // EraseCallback
    if (result < 0) func_8009E464(card, result);
    return result;
}

void func_800A1F64(int32_t chan, int32_t result) {
    uint8_t *card = (uint8_t *)(0x801EF950u + chan * 0x110);
    CARDCallback callback = *(CARDCallback *)(card + 0xD0);
    *(CARDCallback *)(card + 0xD0) = 0;

    if (result < 0) goto error;
    result = func_8009E9D8(chan, *(uint16_t *)(card + 0xBE), callback);   // card->startBlock
    if (result < 0) goto error;
    return;

error:
    func_8009E464(card, result);
    if (callback) callback(chan, result);
}
}
