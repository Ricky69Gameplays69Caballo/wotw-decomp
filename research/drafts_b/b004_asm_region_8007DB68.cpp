// UNVERIFIED draft. asm_region_8007DB68 (0x8007DB68..0x8007DC2C): a fragment entered with r31 = 0x801E4B20 (the link context of
// b003) and no prologue of its own (it saves the link register in r30 and returns through it).
#include "H_common.h"
extern "C" {

static const uint32_t kCtx = 0x801E4B20u;

// Issues a drive inquiry (DVD interface command word 0x12000000, 0x20-byte DMA into 0x801ED340) when the helper at 0x8007DB3C
// reports "not ready" (the `bne` after the call tests the helper's condition register result), copies the
// 0x20 byte reply plus two words of the OS boot area into the context packet buffer, and sends the packet through the
// context's transmit callback (+0x6A4).  A transmit error jumps to the shared report tail 0x8007D64C.
void asm_region_8007DB68(void) {
    const bool already_ready = reinterpret_cast<int32_t (*)(void)>(0x8007DB3Cu)() != 0;   // result is taken from the CR set by the callee
    uint32_t r4_after = 0;
    if (!already_ready) {
        reinterpret_cast<void (*)(uint32_t, uint32_t)>(0x80089CF4u)(0x801ED340u, 0x20u);  // invalidate the DMA target (DCInvalidateRange)
        const uint32_t di = 0xCC006000u;                                               // DVD interface registers
        U32(di + 0x00u) = 0x14u;                    // status: clear interrupts / break
        U32(di + 0x08u) = 0x12000000u;              // command buffer 0: DVD inquiry
        U32(di + 0x0Cu) = 0;
        U32(di + 0x10u) = 0;
        U32(di + 0x14u) = 0x801ED340u;              // DMA address
        U32(di + 0x18u) = 0x20u;                    // DMA length
        U32(di + 0x1Cu) = 3u;                       // start DMA transfer
        reinterpret_cast<void (*)(void)>(0x8007DB54u)();   // waits for completion; r4 is left as its result
    }
    // packet header words follow the first word of the buffer at ctx+0x708
    uint32_t dst = kCtx + 0x708u;
    U32(dst) = r4_after;
    uint32_t src = 0x80000024u;                     // OS globals: two words starting at 0x80000028
    U32(dst + 4u) = U32(src + 4u);
    U32(dst + 8u) = U32(src + 8u);
    reinterpret_cast<void (*)(uint32_t, uint32_t, uint32_t)>(0x8007D120u)(dst + 12u, 0x801ED340u, 0x20u);   // copy the inquiry reply
    // length field (big-endian halfword store at ctx+0x702) = 0x2C, total packet length 0x34
    U8(kCtx + 0x702u) = 0x00u; U8(kCtx + 0x703u) = 0x2Cu;
    if (reinterpret_cast<int32_t (*)(uint32_t, uint32_t)>(U32(kCtx + 0x6A4u))(kCtx + 0x700u, 0x34u) != 0)
        reinterpret_cast<void (*)(void)>(0x8007D64Cu)();
}
}
