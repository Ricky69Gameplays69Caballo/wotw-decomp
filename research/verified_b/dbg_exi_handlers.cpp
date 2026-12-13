// Debugger EXI interrupt handlers. 0x800804A0 waits for the incoming packet length (func_8007F67C), reads the
// packet into the receive buffer (0x801ED3A0), latches its first word (0x801ED398), acknowledges with an 8-byte
// reply, clears the pending flag (0x80183CF0) and hands the word to the one-shot callback (0x80183CF4), then
// acknowledges the PI interrupt. 0x80080548 does the same only when a packet is pending (0x801ED394), and always
// drops the callback, masks the EXI interrupt and acknowledges the PI interrupt.
#include <stdint.h>

#define W(a) (*(volatile uint32_t *)(uint32_t)(a))
#define H(a) (*(volatile uint16_t *)(uint32_t)(a))
#define RXBUF 0x801ED3A0u
#define RXWORD W(0x801ED398u)
#define PENDING W(0x801ED394u)
#define BUSY W(0x80183CF0u)
#define CALLBACK W(0x80183CF4u)

extern "C" {
uint32_t func_8007F67C(void);
void func_8007F704(uint32_t buf, uint32_t len);
void func_8007F8C0(uint32_t buf, int len);
}

extern "C" void func_800804A0(void) {
    uint32_t len;
    do
        len = func_8007F67C();
    while (len == 0);
    func_8007F704(RXBUF, len);
    RXWORD = W(RXBUF + 8);
    H(RXBUF + 2) = 0;
    func_8007F8C0(RXBUF, 8);
    uint32_t cb = CALLBACK;
    BUSY = 0;
    if (cb != 0) {
        ((void (*)(uint32_t))cb)(RXWORD);
        CALLBACK = 0;
    }
    W(0xCC003000u) = 0x1000;
}

extern "C" void func_80080548(void) {
    if (PENDING != 0) {
        uint32_t len;
        do
            len = func_8007F67C();
        while (len == 0);
        func_8007F704(RXBUF, len);
        RXWORD = W(RXBUF + 8);
        H(RXBUF + 2) = 0;
        func_8007F8C0(RXBUF, 8);
        uint32_t cb = CALLBACK;
        BUSY = 0;
        if (cb != 0) {
            ((void (*)(uint32_t))cb)(RXWORD);
            CALLBACK = 0;
        }
    }
    CALLBACK = 0;
    W(0xCC006828u) = 8;
    W(0xCC003000u) = 0x1000;
    BUSY = 0;
}
