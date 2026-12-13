// Dolphin CARD bios commands on CARDControl (0x801EF950 + chan * 0x110: latency +0x14, work area +0x80, command
// bytes +0x94, command length +0xA0, DMA mode +0xA4, retry +0xA8, address +0xB0, buffer +0xB4, callbacks +0xC8 /
// +0xCC). __CARDReadSegment (0x8009DF90) and __CARDWritePage (0x8009E0C4) build the 5-byte address command, start
// the card (__CARDStart 0x8009DDDC; busy counts as success) and send the command plus latency padding / start the
// 512- or 128-byte DMA with the transfer callback 0x8009D674; __CARDEraseSector (0x8009E1E0) sends the 3-byte erase
// command. Any EXI failure clears the pending callback, releases the channel and returns CARD_RESULT_NOCARD (-3).
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define B(a) (*(volatile uint8_t *)(uint32_t)(a))
#define CARD_BLOCK 0x801EF950u
#define CARD_RESULT_BUSY (-1)
#define CARD_RESULT_NOCARD (-3)
#define TX_CALLBACK ((void *)0x8009D674u)

extern "C" {
int func_8009DDDC(int chan, void *txCallback, void *exiCallback);     // __CARDStart
int func_8008F248(int chan, void *buf, int len, int type);      // EXIImmEx
int func_8008F2E8(int chan, uint32_t buf, uint32_t len, uint32_t type, void *cb);   // EXIDma
int func_8008FC80(int chan);                                    // EXIDeselect
int func_80090408(int chan);                                    // EXIUnlock
}

static inline void address_command(uint32_t card, uint8_t op) {
    B(card + 0x94) = op;
    B(card + 0x95) = (W(card + 0xB0) >> 17) & 0x7F;
    B(card + 0x96) = (W(card + 0xB0) >> 9) & 0xFF;
    B(card + 0x97) = (W(card + 0xB0) >> 7) & 3;
    B(card + 0x98) = W(card + 0xB0) & 0x7F;
}

extern "C" int func_8009DF90(int chan, void *callback) {
    uint32_t card = CARD_BLOCK + chan * 0x110;
    address_command(card, 0x52);
    W(card + 0xA0) = 5;
    W(card + 0xA4) = 0;
    W(card + 0xA8) = 0;
    int result = func_8009DDDC(chan, callback, 0);
    if (result == CARD_RESULT_BUSY)
        return 0;
    if (result < 0)
        return result;
    if (!func_8008F248(chan, (void *)(card + 0x94), W(card + 0xA0), 1) ||
        !func_8008F248(chan, (void *)(W(card + 0x80) + 0x200), W(card + 0x14), 1) ||
        !func_8008F2E8(chan, W(card + 0xB4), 0x200, W(card + 0xA4), TX_CALLBACK)) {
        W(card + 0xC8) = 0;
        func_8008FC80(chan);
        func_80090408(chan);
        return CARD_RESULT_NOCARD;
    }
    return 0;
}

extern "C" int func_8009E0C4(int chan, void *callback) {
    uint32_t card = CARD_BLOCK + chan * 0x110;
    address_command(card, 0xF2);
    W(card + 0xA0) = 5;
    W(card + 0xA4) = 1;
    W(card + 0xA8) = 3;
    int result = func_8009DDDC(chan, 0, callback);
    if (result == CARD_RESULT_BUSY)
        return 0;
    if (result < 0)
        return result;
    if (!func_8008F248(chan, (void *)(card + 0x94), W(card + 0xA0), 1) ||
        !func_8008F2E8(chan, W(card + 0xB4), 0x80, W(card + 0xA4), TX_CALLBACK)) {
        W(card + 0xCC) = 0;
        func_8008FC80(chan);
        func_80090408(chan);
        return CARD_RESULT_NOCARD;
    }
    return 0;
}

extern "C" int func_8009E1E0(int chan, uint32_t addr, void *callback) {
    uint32_t card = CARD_BLOCK + chan * 0x110;
    B(card + 0x94) = 0xF1;
    B(card + 0x95) = (addr >> 17) & 0x7F;
    B(card + 0x96) = (addr >> 9) & 0xFF;
    W(card + 0xA0) = 3;
    W(card + 0xA4) = 0xFFFFFFFF;
    W(card + 0xA8) = 3;
    int result = func_8009DDDC(chan, 0, callback);
    if (result == CARD_RESULT_BUSY)
        return 0;
    if (result < 0)
        return result;
    if (!func_8008F248(chan, (void *)(card + 0x94), W(card + 0xA0), 1)) {
        W(card + 0xCC) = 0;
        result = CARD_RESULT_NOCARD;
    } else {
        result = 0;
    }
    func_8008FC80(chan);
    func_80090408(chan);
    return result;
}
