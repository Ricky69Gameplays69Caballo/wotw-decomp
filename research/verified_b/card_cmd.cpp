// Dolphin CARD bios. 0x8009D7A0 sends the 2-byte command 0x81 (with the flag byte 1 / 0) to the card on a channel,
// 0x8009D950 the 1-byte command 0x89 (clear status); both select the card at 16 MHz and return 0 or
// CARD_RESULT_NOCARD (-3). TimeoutHandler (0x8009D9FC) is the card alarm: it finds the channel from the alarm
// (CARDControl at 0x801EF950, 0x110 each, alarm at +0xE0) and, for an attached card, drops the EXI callback and
// fails the pending command (+0xCC) with CARD_RESULT_IOERROR (-5).
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define CARD_BLOCK 0x801EF950u
#define CARD_RESULT_NOCARD (-3)
#define CARD_RESULT_IOERROR (-5)

extern "C" {
int func_8008FB54(int chan, int dev, int freq);                 // EXISelect
int func_8008FC80(int chan);                                    // EXIDeselect
int func_8008EFEC(int chan, void *buf, int len, int type, void *cb);   // EXIImm
int func_8008F3D4(int chan);                                    // EXISync
void *func_8008F668(int chan, void *cb);                        // EXISetExiCallback
}

extern "C" int func_8009D7A0(int chan, int flag) {
    uint32_t cmd;
    int err;
    if (!func_8008FB54(chan, 0, 4))
        return CARD_RESULT_NOCARD;
    cmd = flag ? 0x81010000u : 0x81000000u;
    err = !func_8008EFEC(chan, &cmd, 2, 1, 0);
    err |= !func_8008F3D4(chan);
    err |= !func_8008FC80(chan);
    return err ? CARD_RESULT_NOCARD : 0;
}

extern "C" int func_8009D950(int chan) {
    uint32_t cmd;
    int err;
    if (!func_8008FB54(chan, 0, 4))
        return CARD_RESULT_NOCARD;
    cmd = 0x89000000u;
    err = !func_8008EFEC(chan, &cmd, 1, 1, 0);
    err |= !func_8008F3D4(chan);
    err |= !func_8008FC80(chan);
    return err ? CARD_RESULT_NOCARD : 0;
}

extern "C" void func_8009D9FC(uint32_t alarm) {
    int chan = 0;
    uint32_t card = CARD_BLOCK;
    if (alarm != CARD_BLOCK + 0xE0) {
        card = CARD_BLOCK + 0x110;
        chan = 1;
        if (alarm != CARD_BLOCK + 0x1F0)
            chan = 2;
    }
    if (W(card) == 0)
        return;
    func_8008F668(chan, 0);
    uint32_t cb = W(card + 0xCC);
    if (cb != 0) {
        W(card + 0xCC) = 0;
        ((void (*)(int, int))cb)(chan, CARD_RESULT_IOERROR);
    }
}
