// Dolphin CARD CARDCreate.c: CARDCreateAsync (0x800A15E4, func_800A15E4).
#include <stdint.h>
extern "C" {

typedef void (*CARDCallback)(int32_t chan, int32_t result);

uint32_t func_80082B58(const char *s);                          // strlen
char *func_80082BC4(char *dst, const char *src, uint32_t n);    // strncpy
int func_800C91D4(const void *a, const void *b, uint32_t n);    // memcmp
int32_t func_8009E3AC(int32_t chan, uint8_t **card);            // __CARDGetControlBlock
int32_t func_8009E464(uint8_t *card, int32_t result);           // __CARDPutControlBlock
uint8_t *func_8009EB20(uint8_t *card);                          // __CARDGetDirBlock
uint16_t *func_8009E71C(uint8_t *card);                         // __CARDGetFatBlock
int func_800A0F1C(uint8_t *ent, const char *fileName);          // __CARDCompareFileName
int32_t func_8009E8C0(int32_t chan, uint32_t cBlock, void *cb); // __CARDAllocBlock

int32_t func_800A15E4(int32_t chan, const char *fileName, uint32_t size, int32_t *fileInfo, CARDCallback callback) {
    uint8_t *card;
    uint8_t *dir;
    uint8_t *ent;
    int32_t result;
    uint16_t fileNo;
    uint16_t freeNo;
    uint16_t *fat;

    if (func_80082B58(fileName) > 32) return -12;               // CARD_RESULT_NAMETOOLONG
    result = func_8009E3AC(chan, &card);
    if (result < 0) return result;
    if (size == 0 || size % *(uint32_t *)(card + 0xC) != 0) return -128;

    freeNo = (uint16_t)-1;
    dir = func_8009EB20(card);
    for (fileNo = 0; fileNo < 127; fileNo++) {
        ent = dir + fileNo * 0x40;
        if (ent[0] == 0xFF) {
            if (freeNo == (uint16_t)-1) freeNo = fileNo;
        } else if (func_800C91D4(ent, *(uint8_t **)(card + 0x10C), 4) == 0 &&
                   func_800C91D4(ent + 4, *(uint8_t **)(card + 0x10C) + 4, 2) == 0 &&
                   func_800A0F1C(ent, fileName)) {
            return func_8009E464(card, -7);                     // CARD_RESULT_EXIST
        }
    }
    if (freeNo == (uint16_t)-1) return func_8009E464(card, -8); // CARD_RESULT_NOENT

    fat = func_8009E71C(card);
    if (*(uint32_t *)(card + 0xC) * fat[3] < size) return func_8009E464(card, -9);   // CARD_RESULT_INSSPACE

    *(CARDCallback *)(card + 0xD0) = callback ? callback : (CARDCallback)0x8009D480u;
    *(uint16_t *)(card + 0xBC) = freeNo;
    ent = dir + freeNo * 0x40;
    *(uint16_t *)(ent + 0x38) = (uint16_t)(size / *(uint32_t *)(card + 0xC));
    func_80082BC4((char *)ent + 8, fileName, 32);

    *(int32_t **)(card + 0xC0) = fileInfo;
    fileInfo[0] = chan;
    fileInfo[1] = freeNo;

    result = func_8009E8C0(chan, size / *(uint32_t *)(card + 0xC), (void *)0x800A14B4u);   // CreateCallbackFat
    if (result < 0) return func_8009E464(card, result);
    return result;
}
}
