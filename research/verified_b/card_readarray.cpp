// Dolphin CARD unlock: ReadArrayUnlock (0x800A27C8). Reads len bytes of the card's unlock area at a 4 KB-aligned
// sector with the read command (sector address bits laid out for mode 0, or the raw top bytes otherwise), the
// latency padding and the data; returns 0 or CARD_RESULT_NOCARD (-3).
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define CARD_BLOCK 0x801EF950u
#define CARD_RESULT_NOCARD (-3)

extern "C" {
int func_8008FB54(int chan, int dev, int freq);                 // EXISelect
int func_8008FC80(int chan);                                    // EXIDeselect
int func_8008F248(int chan, void *buf, int len, int type);      // EXIImmEx
void *func_80082874(void *p, int c, uint32_t n);                // memset
}

extern "C" int func_800A27C8(int chan, uint32_t sector, void *buf, int len, int mode) {
    uint32_t card = CARD_BLOCK + chan * 0x110;
    uint8_t cmd[5];
    int err;
    if (!func_8008FB54(chan, 0, 4))
        return CARD_RESULT_NOCARD;
    sector &= 0xFFFFF000u;
    func_80082874(cmd, 0, 5);
    cmd[0] = 0x52;
    if (mode == 0) {
        cmd[1] = (sector >> 29) & 3;
        cmd[2] = (sector >> 21) & 0xFF;
        cmd[3] = (sector >> 19) & 3;
        cmd[4] = (sector >> 12) & 0x7F;
    } else {
        cmd[1] = sector >> 24;
        cmd[2] = (sector >> 16) & 0xFF;
    }
    err = !func_8008F248(chan, cmd, 5, 1);
    err |= !func_8008F248(chan, (void *)(W(card + 0x80) + 0x200), W(card + 0x14), 1);
    err |= !func_8008F248(chan, buf, len, 0);
    err |= !func_8008FC80(chan);
    return err ? CARD_RESULT_NOCARD : 0;
}
