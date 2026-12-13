// Dolphin CARD: CARDGetStatus (0x800A2310). For an accessible directory entry (0x800A114C) copies the file's game
// code, company, size, name, time, banner / icon fields and comment address into the CARDStat and lets
// 0x800A2118 compute the icon offsets.
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define H(a) (*(volatile uint16_t *)(uint32_t)(a))
#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define CARD_RESULT_FATAL_ERROR (-128)

extern "C" {
int func_8009E3AC(int chan, uint8_t **card);                    // __CARDGetControlBlock
int func_8009E464(uint8_t *card, int result);                   // __CARDPutControlBlock
uint8_t *func_8009EB20(uint8_t *card);                          // __CARDGetDirBlock
int func_800A114C(uint8_t *card, uint8_t *ent);                 // __CARDIsReadable-style access check
void *func_800827D0(void *dst, const void *src, uint32_t n);    // memcpy
void func_800A2118(uint8_t *ent, uint8_t *stat);                // UpdateIconOffsets
}

extern "C" int func_800A2310(int chan, int fileNo, uint8_t *stat) {
    uint8_t *card;
    int result;
    if (fileNo < 0 || fileNo >= 127)
        return CARD_RESULT_FATAL_ERROR;
    result = func_8009E3AC(chan, &card);
    if (result < 0)
        return result;
    uint8_t *ent = func_8009EB20(card) + fileNo * 0x40;
    result = func_800A114C(card, ent);
    if (result >= 0) {
        func_800827D0(stat + 0x28, ent, 4);
        func_800827D0(stat + 0x2C, ent + 4, 2);
        W(stat + 0x20) = H(ent + 0x38) * W(card + 0xC);
        func_800827D0(stat, ent + 8, 0x20);
        W(stat + 0x24) = W(ent + 0x28);
        B(stat + 0x2E) = B(ent + 7);
        W(stat + 0x30) = W(ent + 0x2C);
        H(stat + 0x34) = H(ent + 0x30);
        H(stat + 0x36) = H(ent + 0x32);
        W(stat + 0x38) = W(ent + 0x3C);
        func_800A2118(ent, stat);
    }
    return func_8009E464(card, result);
}
