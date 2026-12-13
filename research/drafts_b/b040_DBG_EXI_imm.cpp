// UNVERIFIED draft (debugger-private copy of the EXI immediate transfer code, 0xCC006800 = EXI channel 0).
//   func_800AB32C (0x800AB32C, first 0x40 bytes of the listed span), func_800AB9D0 = DBGEXIImm start (0x800AB9D0, 580 B), func_800ABC14 = DBGEXISync (0x800ABC14, 408 B).
// The per-channel state record is a global pointer at r13-0x7CF8:  +0x04 transfer-complete callback, +0x0C state flags (bit1 = busy/selected, bit2 = selected),
// +0x10 pending read length, +0x14 destination buffer pointer.
#include "H_common.h"
extern "C" {

#define EXI_REGS 0xCC006800u
#define DBG_EXI  U32(0x802613A0u - 0x7CF8u)

// ---- func_800AB32C : mark a global done-flag and call the optional user hook (function pointer at r13-0x7658) with argument 0
void func_800AB32C(void) {
    U8(U32(0x802613A0u - 0x7D00u)) = 1;                                   // *flag_ptr = 1  (r13-0x7D00 holds the flag address)
    const uint32_t hook = U32(0x802613A0u - 0x7658u);
    if (hook != 0) reinterpret_cast<void (*)(int)>(hook)(0);
}

// ---- func_800AB9D0(buffer = r3, length = r4, type = r5 (0 read, 1 write), callback = r6) : starts an immediate transfer of 1..4 bytes
// returns 1 when started, 0 when the channel is not selected (flags bit1 clear and bit2 clear)
int DBGEXIImm(const uint8_t *buffer, int length, uint32_t type, void (*callback)(int)) {
    const uint32_t ie = reinterpret_cast<uint32_t (*)(void)>(0x8008B060u)();          // OSDisableInterrupts
    uint32_t &flags = *reinterpret_cast<uint32_t *>(DBG_EXI + 0xC);
    if ((flags & 3u) == 0 && !(flags & 4u)) {                                          // not selected
        reinterpret_cast<void (*)(uint32_t)>(0x8008B088u)(ie);                         // OSRestoreInterrupts
        return 0;
    }
    *reinterpret_cast<void (**)(int)>(DBG_EXI + 4) = callback;
    if (*reinterpret_cast<uint32_t *>(DBG_EXI + 4) != 0) {                             // a callback requested: enable the transfer-complete interrupt
        reinterpret_cast<void (*)(int, int)>(0x800ABDACu)(0, 1);                       // set interrupt-enable bit in the channel
        reinterpret_cast<uint32_t (*)(uint32_t)>(0x8008B4B0u)(0x00200000u >> (2 * 3));  // __OSUnmaskInterrupts(EXI0 TC bit)
    }
    flags |= 2u;                                                                        // transfer in progress
    if (type != 0) {                                                                    // write: pack the bytes MSB first into the data register
        uint32_t packed = 0;
        for (int i = 0; i < length; ++i) packed |= static_cast<uint32_t>(buffer[i]) << ((3 - i) * 8);
        U32(EXI_REGS + 0x38) = packed;                                                  // EXI IMM data register (0xCC006838)
    }
    *reinterpret_cast<const uint8_t **>(DBG_EXI + 0x14) = buffer;                       // remember the buffer for the sync
    *reinterpret_cast<int *>(DBG_EXI + 0x10) = (type == 1) ? 0 : length;                // read length to copy back at sync time
    U32(EXI_REGS + 0x34) = (type << 2) | 1u | (static_cast<uint32_t>(length - 1) << 4);  // control: start, type, length-1
    reinterpret_cast<void (*)(uint32_t)>(0x8008B088u)(ie);
    return 1;
}

// ---- func_800ABC14 = DBGEXISync : waits until the immediate transfer has finished (control bit 0 clear) and copies a read result back
// loop at 0x800ABD84: while (state->flags & 4) { if (!(EXI_CR & 1)) { ...complete... } }  (returns when the channel is no longer selected)
void DBGEXISync(void) {
    uint32_t channel_registers = EXI_REGS;
    while (*reinterpret_cast<uint32_t *>(DBG_EXI + 0xC) & 4u) {                          // channel still selected
        if (U32(channel_registers + 0x34) & 1u) continue;                                // transfer register busy: spin
        const uint32_t ie = reinterpret_cast<uint32_t (*)(void)>(0x8008B060u)();
        uint32_t &flags = *reinterpret_cast<uint32_t *>(DBG_EXI + 0xC);
        if ((flags & 3u) != 0) {
            if ((flags & 2u) != 0) {
                const int read_length = *reinterpret_cast<int *>(DBG_EXI + 0x10);
                if (read_length > 0) {                                                   // unpack the data register MSB first into the caller's buffer
                    uint8_t *dest = *reinterpret_cast<uint8_t **>(DBG_EXI + 0x14);
                    const uint32_t value = U32(EXI_REGS + 0x38);
                    for (int i = 0; i < read_length; ++i) dest[i] = static_cast<uint8_t>(value >> ((3 - i) * 8));
                }
                flags &= ~2u;                                                            // transfer complete
            }
        }
        reinterpret_cast<void (*)(uint32_t)>(0x8008B088u)(ie);
        break;
    }
}
}
