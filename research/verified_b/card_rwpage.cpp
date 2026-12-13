// Dolphin CARD. __CARDRead (0x800A3998) records the user callback (+0xD4), the number of 512-byte segments
// (+0xAC), address (+0xB0) and buffer (+0xB4) and starts the first segment read with ReadCallback (0x800A38BC).
// WriteCallback (0x800A39FC) steps the write by one 128-byte page (+0xB8 offset, +0xB0 address, +0xB4 buffer)
// and writes the next page with itself as completion until the count (+0xAC) runs out or a step fails; then it
// releases the control block unless an API callback (+0xD0) will, and reports to the user callback.
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define CARD_BLOCK 0x801EF950u
#define CARD_RESULT_NOCARD (-3)

extern "C" {
int func_8009DF90(int chan, void *callback);                    // __CARDReadSegment
int func_8009E0C4(int chan, void *callback);                    // __CARDWritePage
int func_8009E464(uint8_t *card, int result);                   // __CARDPutControlBlock
}

extern "C" int func_800A3998(int chan, uint32_t addr, uint32_t length, void *dst, void *callback) {
    uint8_t *card = (uint8_t *)(CARD_BLOCK + chan * 0x110);
    if (W(card) == 0)
        return CARD_RESULT_NOCARD;
    W(card + 0xD4) = (uint32_t)callback;
    W(card + 0xAC) = length >> 9;
    W(card + 0xB0) = addr;
    W(card + 0xB4) = (uint32_t)dst;
    return func_8009DF90(chan, (void *)0x800A38BCu);
}

extern "C" void func_800A39FC(int chan, int result) {
    uint8_t *card = (uint8_t *)(CARD_BLOCK + chan * 0x110);
    if (result >= 0) {
        W(card + 0xB8) = W(card + 0xB8) + 0x80;
        W(card + 0xB0) = W(card + 0xB0) + 0x80;
        W(card + 0xB4) = W(card + 0xB4) + 0x80;
        int left = (int)W(card + 0xAC) - 1;
        W(card + 0xAC) = left;
        if (left > 0) {
            result = func_8009E0C4(chan, (void *)0x800A39FCu);
            if (result >= 0)
                return;
        }
    }
    if (W(card + 0xD0) == 0)
        func_8009E464(card, result);
    uint32_t cb = W(card + 0xD4);
    if (cb != 0) {
        W(card + 0xD4) = 0;
        ((void (*)(int, int))cb)(chan, result);
    }
}
