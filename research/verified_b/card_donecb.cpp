// Dolphin CARD CARDUnlock.c: DoneCallback (0x800A3598), the DSP task completion handler of the unlock sequence.
#include <stdint.h>
extern "C" {

int32_t func_800A290C(void);                                    // DummyLen
int32_t func_800A27C8(int32_t chan, uint32_t address, void *data, int32_t length, int mode);   // ReadArrayUnlock
int func_80090408(int32_t chan);                                // EXIUnlock
void func_800A0318(int32_t chan, int32_t result);               // __CARDMountCallback
int32_t func_8009D860(int32_t chan, uint8_t *status);           // __CARDReadStatus
int func_8008F858(int32_t chan);                                // EXIProbe

#define __CARDBlock 0x801EF950u

static inline uint32_t exnor(uint32_t data, uint32_t lshift) {
    uint32_t wk;
    uint32_t w = data;
    uint32_t i;
    for (i = 0; i < lshift; i++) {
        wk = ~(w ^ (w << 7) ^ (w << 15) ^ (w << 23));
        w = (w << 1) | ((wk >> 30) & 0x00000002);
    }
    return w;
}

void DoneCallback(void *task) {
    uint8_t rbuf[64];
    uint32_t data;
    int32_t dummy;
    int32_t rlen;
    uint32_t rshift;
    uint8_t unk;
    uint32_t wk, wk1;
    uint32_t Ans2;
    int32_t chan;
    uint8_t *card;
    int32_t result;
    uint8_t *input;
    uint8_t *output;
    uint32_t *scramble;

    if (task == (void *)(__CARDBlock + 0x30)) {               // &__CARDBlock[0].task
        chan = 0;
        card = (uint8_t *)__CARDBlock;
    } else {
        card = (uint8_t *)(__CARDBlock + 0x110);
        chan = task == (void *)(__CARDBlock + 0x140) ? 1 : 2;
    }
    scramble = (uint32_t *)(card + 0x2C);
    input = (uint8_t *)((*(uint32_t *)(card + 0x80) + 0x10 + 31) & ~31u);   // OSRoundUp32B(workArea + sizeof(CARDDecParam))
    output = input + 32;
    Ans2 = *(uint32_t *)output;

    dummy = func_800A290C();
    rlen = dummy;
    data = (Ans2 ^ *scramble) & 0xFFFF0000;
    if (func_800A27C8(chan, data, rbuf, rlen, 1) < 0) {
        func_80090408(chan);
        func_800A0318(chan, -3);                               // CARD_RESULT_NOCARD
        return;
    }

    rshift = (uint32_t)((dummy + 4 + *(int32_t *)(card + 0x14)) * 8 + 1);   // card->latency
    wk = exnor(*scramble, rshift);
    wk1 = ~(wk ^ (wk << 7) ^ (wk << 15) ^ (wk << 23));
    *scramble = wk | ((wk1 >> 31) & 1);

    dummy = func_800A290C();
    rlen = dummy;
    data = ((Ans2 << 16) ^ *scramble) & 0xFFFF0000;
    if (func_800A27C8(chan, data, rbuf, rlen, 1) < 0) {
        func_80090408(chan);
        func_800A0318(chan, -3);
        return;
    }

    result = func_8009D860(chan, &unk);
    if (!func_8008F858(chan)) {
        func_80090408(chan);
        func_800A0318(chan, -3);
        return;
    }
    if (result == 0 && !(unk & 0x40)) {
        func_80090408(chan);
        result = -5;                                           // CARD_RESULT_IOERROR
    }
    func_800A0318(chan, result);
}
}
