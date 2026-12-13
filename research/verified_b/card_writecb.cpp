// Dolphin CARD CARDWrite.c: WriteCallback (0x800A1C30, func_800A1C30), EraseCallback (0x800A1DA0, func_800A1DA0).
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

uint8_t *func_8009EB20(uint8_t *card);                    // __CARDGetDirBlock
uint16_t *func_8009E71C(uint8_t *card);                   // __CARDGetFatBlock
int32_t func_8009E464(uint8_t *card, int32_t result);     // __CARDPutControlBlock
int64_t func_8008E848(void);                              // OSGetTime
int64_t func_8007FF50(int64_t a, int64_t b);              // __div2i
int32_t func_8009ECC0(int32_t chan, CARDCallback cb);     // __CARDUpdateDir
int32_t func_8009E1E0(int32_t chan, uint32_t addr, void *cb);   // __CARDEraseSector
int32_t func_800A3AD8(int32_t chan, uint32_t addr, int32_t length, void *src, void *cb);   // __CARDWrite

#define CARD(chan) ((uint8_t *)(0x801EF950u + (chan) * 0x110))
#define SECTOR(card) (*(int32_t *)((card) + 0xC))
#define CBLOCK(card) (*(uint16_t *)((card) + 0x10))

void func_800A1C30(int32_t chan, int32_t result) {
    uint8_t *card = CARD(chan);
    CARDFileInfo *fileInfo;
    CARDCallback callback;
    uint16_t *fat;
    uint8_t *ent;

    if (result < 0) goto error;
    fileInfo = *(CARDFileInfo **)(card + 0xC0);
    if (fileInfo->length < 0) {
        result = -14;                                    // CARD_RESULT_CANCELED
        goto error;
    }
    fileInfo->length -= SECTOR(card);
    if (fileInfo->length <= 0) {
        ent = func_8009EB20(card) + fileInfo->fileNo * 0x40;
        *(uint32_t *)(ent + 0x28) = (uint32_t)func_8007FF50(func_8008E848(), *(uint32_t *)0x800000F8u / 4);   // ent->time = OSTicksToSeconds(OSGetTime())
        callback = *(CARDCallback *)(card + 0xD0);
        *(CARDCallback *)(card + 0xD0) = 0;
        result = func_8009ECC0(chan, callback);
    } else {
        fat = func_8009E71C(card);
        fileInfo->offset += SECTOR(card);
        fileInfo->iBlock = fat[fileInfo->iBlock];
        if (fileInfo->iBlock < 5 || CBLOCK(card) <= fileInfo->iBlock) {
            result = -6;                                 // CARD_RESULT_BROKEN
            goto error;
        }
        result = func_8009E1E0(chan, SECTOR(card) * fileInfo->iBlock, (void *)0x800A1DA0u);   // EraseCallback
    }
    if (result < 0) goto error;
    return;

error:
    callback = *(CARDCallback *)(card + 0xD0);
    *(CARDCallback *)(card + 0xD0) = 0;
    func_8009E464(card, result);
    callback(chan, result);
}

void func_800A1DA0(int32_t chan, int32_t result) {
    uint8_t *card = CARD(chan);
    CARDFileInfo *fileInfo;
    CARDCallback callback;

    if (result < 0) goto error;
    fileInfo = *(CARDFileInfo **)(card + 0xC0);
    result = func_800A3AD8(chan, SECTOR(card) * fileInfo->iBlock, SECTOR(card), *(void **)(card + 0xB4), (void *)0x800A1C30u);   // WriteCallback
    if (result < 0) goto error;
    return;

error:
    callback = *(CARDCallback *)(card + 0xD0);
    *(CARDCallback *)(card + 0xD0) = 0;
    func_8009E464(card, result);
    callback(chan, result);
}
}
