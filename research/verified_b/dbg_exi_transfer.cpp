// Debugger EXI transfer helpers. 0x80080960 resets the EXI channel (select off, start a 1-byte DMA) between the
// lock / unlock calls. 0x800809A4 finishes a transfer of n bytes: when the 32-byte-rounded length matches the
// expected one (0x801ED408) it advances the transfer offset (0x801ED404) and continues with the next block
// (0x801ED3E0), otherwise it flags the transfer as failed (offset -1, status 0x31100) and resets the channel.
// 0x80080A24 reports the EXI clock divider for a bus speed: 0x52100 above 0x5705FFFF Hz, else 0.
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))

extern "C" {
void func_80080894(void);
void func_800808B4(void);
void func_800808D8(uint32_t xfer);
}

extern "C" void func_80080960(void) {
    func_80080894();
    W(0xCC006008u) = 0;
    W(0xCC00601Cu) = 1;
    func_800808B4();
}

extern "C" void func_800809A4(uint32_t n) {
    uint32_t len = (n + 0x1F) & ~0x1Fu;
    if ((int)len == (int)W(0x801ED408u)) {
        W(0x801ED400u) = 0;
        W(0x801ED404u) = W(0x801ED404u) + len;
        func_800808D8(0x801ED3E0u);
    } else {
        W(0x801ED404u) = 0xFFFFFFFF;
        W(0x801ED400u) = 0x31100;
        func_80080960();
    }
}

extern "C" uint32_t func_80080A24(int hz) {
    return hz > 0x5705FFFF ? 0x52100 : 0;
}
