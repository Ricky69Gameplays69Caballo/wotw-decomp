// Dolphin CARD: CARDDeleteAsync (0x800A2008). Finds the file, refuses an open one (__CARDIsOpened 0x800A14AC),
// clears its directory entry (remembering its start block in +0xBE for the FAT update), stores the user callback
// (or the default 0x8009D480) and writes the directory with DeleteCallback (0x800A1F64).
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define H(a) (*(volatile uint16_t *)(uint32_t)(a))
#define CARD_RESULT_BUSY (-1)

extern "C" {
int func_8009E3AC(int chan, uint8_t **card);                    // __CARDGetControlBlock
int func_8009E464(uint8_t *card, int result);                   // __CARDPutControlBlock
uint8_t *func_8009EB20(uint8_t *card);                          // __CARDGetDirBlock
int func_800A1240(uint8_t *card, const char *fileName, int *fileNo);   // __CARDGetFileNo
int func_800A14AC(uint8_t *card, int fileNo);                   // __CARDIsOpened
void *func_80082874(void *p, int c, uint32_t n);                // memset
int func_8009ECC0(int chan, void *callback);                    // __CARDUpdateDir
}

extern "C" int func_800A2008(int chan, const char *fileName, void *callback) {
    uint8_t *card;
    int fileNo, result;
    result = func_8009E3AC(chan, &card);
    if (result < 0)
        return result;
    result = func_800A1240(card, fileName, &fileNo);
    if (result < 0)
        return func_8009E464(card, result);
    if (func_800A14AC(card, fileNo) != 0)
        return func_8009E464(card, CARD_RESULT_BUSY);
    uint8_t *ent = func_8009EB20(card) + fileNo * 0x40;
    H(card + 0xBE) = H(ent + 0x36);
    func_80082874(ent, 0xFF, 0x40);
    W(card + 0xD0) = callback ? (uint32_t)callback : 0x8009D480u;
    result = func_8009ECC0(chan, (void *)0x800A1F64u);
    if (result < 0)
        func_8009E464(card, result);
    return result;
}
