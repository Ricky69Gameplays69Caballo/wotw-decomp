// Dolphin CARD CARDRead.c: __CARDSeek (0x800A1804, func_800A1804).
#include <stdint.h>
extern "C" {

struct CARDFileInfo {
    int32_t chan;      // +0x00
    int32_t fileNo;    // +0x04
    int32_t offset;    // +0x08
    int32_t length;    // +0x0C
    uint16_t iBlock;   // +0x10
};

int32_t func_8009E3AC(int32_t chan, uint8_t **card);   // __CARDGetControlBlock
int32_t func_8009E464(uint8_t *card, int32_t result);  // __CARDPutControlBlock
uint8_t *func_8009EB20(uint8_t *card);                 // __CARDGetDirBlock
uint16_t *func_8009E71C(uint8_t *card);                // __CARDGetFatBlock

#define CBLOCK(card) (*(uint16_t *)((card) + 0x10))
#define SECTOR(card) (*(int32_t *)((card) + 0xC))
#define VALID(card, b) (5 <= (b) && (b) < CBLOCK(card))

int32_t func_800A1804(CARDFileInfo *fileInfo, int32_t length, int32_t offset, uint8_t **pcard) {
    uint8_t *card;
    uint8_t *ent;
    uint16_t *fat;
    int32_t result;

    result = func_8009E3AC(fileInfo->chan, &card);
    if (result < 0) return result;
    if (!VALID(card, fileInfo->iBlock) || CBLOCK(card) * SECTOR(card) <= fileInfo->offset)
        return func_8009E464(card, -128);              // CARD_RESULT_FATAL_ERROR

    ent = func_8009EB20(card) + fileInfo->fileNo * 0x40;
    if (*(uint16_t *)(ent + 0x38) * SECTOR(card) <= offset || *(uint16_t *)(ent + 0x38) * SECTOR(card) < offset + length)
        return func_8009E464(card, -11);               // CARD_RESULT_LIMIT

    *(CARDFileInfo **)(card + 0xC0) = fileInfo;
    fileInfo->length = length;
    if (offset < fileInfo->offset) {
        fileInfo->offset = 0;
        fileInfo->iBlock = *(uint16_t *)(ent + 0x36);  // startBlock
        if (!VALID(card, fileInfo->iBlock)) return func_8009E464(card, -6);   // CARD_RESULT_BROKEN
    }

    fat = func_8009E71C(card);
    while ((uint32_t)fileInfo->offset < (uint32_t)(offset & ~(SECTOR(card) - 1))) {
        fileInfo->offset += SECTOR(card);
        fileInfo->iBlock = fat[fileInfo->iBlock];
        if (!VALID(card, fileInfo->iBlock)) return func_8009E464(card, -6);
    }

    fileInfo->offset = offset;
    *pcard = card;
    return 0;
}
}
