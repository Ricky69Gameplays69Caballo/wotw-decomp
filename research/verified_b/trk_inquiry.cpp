// asm_region_8007DB68 (0x8007DB68..0x8007DC2C): fragment of the TRK-style debug link, entered with r31 = link context (0x801E4B20) and with the caller's
// link register saved in r30. It sends the DVD drive inquiry reply to the host. Expressed here as a function taking the context pointer.
#include <stdint.h>
extern "C" {

void func_80089CF4(uint32_t addr, uint32_t len);                 // DCInvalidateRange
void func_8007D120(uint32_t dst, uint32_t src, uint32_t len);   // memcpy-like word copy
void asm_region_8007D64C(void);                                  // shared report tail

static inline volatile uint32_t &W(uint32_t a) { return *reinterpret_cast<volatile uint32_t *>(a); }

void asm_region_8007DB68(uint32_t ctx) {
    const uint32_t di = 0xCC006000u;                              // DVD interface
    uint32_t status = 0;
    if ((W(di) & 0x14u) == 0) {                                   // 8007DB3C: no pending DI interrupt -> issue the inquiry
        func_80089CF4(0x801ED340u, 0x20u);
        W(di + 0x00) = 0x14u;                                     // clear status interrupts
        W(di + 0x08) = 0x12000000u;                               // DVD inquiry command
        W(di + 0x0C) = 0;
        W(di + 0x10) = 0;
        W(di + 0x14) = 0x801ED340u;                               // DMA address
        W(di + 0x18) = 0x20u;                                     // DMA length
        W(di + 0x1C) = 3u;                                        // start
        do { status = W(di) & 0x14u; } while (status == 0);       // 8007DB54: wait for completion/error
        W(di) = status;                                           // acknowledge
    }
    W(ctx + 0x708) = status;                                      // packet: status, two OS boot words, then the 0x20 byte reply
    W(ctx + 0x70C) = W(0x80000028u);
    W(ctx + 0x710) = W(0x8000002Cu);
    func_8007D120(ctx + 0x714, 0x801ED340u, 0x20u);
    *reinterpret_cast<volatile uint8_t *>(ctx + 0x702) = 0x2C;    // sthbrx: little-endian length halfword (0x002C stored as 2C 00)
    *reinterpret_cast<volatile uint8_t *>(ctx + 0x703) = 0x00;
    int32_t (*transmit)(uint32_t, uint32_t) = reinterpret_cast<int32_t (*)(uint32_t, uint32_t)>(W(ctx + 0x6A4));
    if (transmit(ctx + 0x700, 0x34u) != 0) asm_region_8007D64C();
}
}
