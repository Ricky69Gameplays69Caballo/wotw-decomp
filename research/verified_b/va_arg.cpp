// UNVERIFIED draft. __va_arg (0x8007FF68, 244 bytes): MSL/CodeWarrior PPC EABI va_arg helper.
#include "H_common.h"
extern "C" {

// va_list layout (PPC EABI): byte gpr (next general register index), byte fpr (next float register index),
// word overflow_arg_area at +4, word reg_save_area at +8.
struct VaListTag { int8_t gpr; int8_t fpr; uint16_t reserved; uint8_t *overflow_arg_area; uint8_t *reg_save_area; };

// `type`: 0 = 4-byte integer/pointer (returns the value), 1 = 4-byte item (returns its address), 2 = 8-byte integer (register pair),
//         3 = double (float registers, 8 byte stride starting at reg_save_area+0x20), 4 = 16-byte aggregate (returns its address).
uint32_t __va_arg(VaListTag *ap, uint8_t type) {
    int8_t  *counter   = &ap->gpr;
    int32_t  regs      = 8;       // r5: registers available
    uint32_t size      = 4;       // r8: overflow slot size / alignment
    int32_t  advance   = 1;       // r9: register counter increment
    int32_t  pad       = 0;       // r10: padding register for pair alignment
    uint32_t base      = 0;       // r11: offset of the register save block
    uint32_t stride    = 4;       // r12: bytes per register
    int32_t  index     = ap->gpr; // r6

    if (type == 4) {              // aggregate: 16 byte aligned slot in the overflow area
        uint8_t *p = reinterpret_cast<uint8_t *>((reinterpret_cast<uintptr_t>(ap->overflow_arg_area) + 0xFu) & ~0xFu);
        ap->overflow_arg_area = p + 0x10;
        return reinterpret_cast<uint32_t>(p);
    }
    if (type == 3) {              // double: float register file
        index = ap->fpr; counter = &ap->fpr; size = 8; base = 0x20; stride = 8;
    }
    if (type == 2) {              // 8 byte integer: needs an even register pair
        size = 8; regs = 7;
        if (index & 1) pad = 1;
        advance = 2;
    }
    uint8_t *slot;
    if (index < regs) {           // still in registers
        index += pad;
        slot = ap->reg_save_area + base + static_cast<uint32_t>(index) * stride;
        *counter = static_cast<int8_t>(index + advance);
    } else {                      // overflow area: align to `size`
        *counter = 8;
        uintptr_t aligned = (reinterpret_cast<uintptr_t>(ap->overflow_arg_area) + size - 1u) & ~(static_cast<uintptr_t>(size) - 1u);
        slot = reinterpret_cast<uint8_t *>(aligned);
        ap->overflow_arg_area = slot + size;
    }
    if (type == 0) return *reinterpret_cast<uint32_t *>(slot);        // plain value for 4-byte integers
    return reinterpret_cast<uint32_t>(slot);                           // address of the argument otherwise
}
}
