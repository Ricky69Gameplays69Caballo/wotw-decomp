// Dolphin SI: SIDecodeType (0x80092598). Turns a raw SI device-type word into a device type or error code: errors
// first (no response 8, transfer errors 0x40, busy 0x80), then the N64 devices by exact id, the GameCube family
// (WaveBird receiver / controller variants, keyboard-type ids) or 0x40 for anything unknown.
#include <stdint.h>

#define SI_ERROR_NO_RESPONSE 0x08
#define SI_ERROR_UNKNOWN 0x40
#define SI_ERROR_BUSY 0x80
#define SI_TYPE_MASK 0x18000000u
#define SI_TYPE_GC 0x08000000u
#define SI_GC_WIRELESS 0x80000000u
#define SI_WIRELESS_RECEIVED 0x40000000u
#define SI_WIRELESS_FIX_ID 0x00100000u
#define SI_WIRELESS_LITE_MASK 0x0C000000u
#define SI_WIRELESS_CONT_MASK 0x02000000u

extern "C" uint32_t func_80092598(uint32_t type) {
    uint32_t error = type & 0xFF;
    type &= ~0xFFu;
    if (error & SI_ERROR_NO_RESPONSE)
        return SI_ERROR_NO_RESPONSE;
    if (error & 0x47)
        return SI_ERROR_UNKNOWN;
    if (error)
        return SI_ERROR_BUSY;
    if ((type & SI_TYPE_MASK) == 0) {                           // N64
        switch ((int32_t)(type & 0xFFFF0000u)) {
        case 0x00010000:
        case 0x00020000:
        case 0x00040000:
        case 0x02000000:
        case 0x05000000:
            return type & 0xFFFF0000u;
        default:
            return SI_ERROR_UNKNOWN;
        }
    }
    if ((type & SI_TYPE_MASK) != SI_TYPE_GC)
        return SI_ERROR_UNKNOWN;
    switch ((int32_t)(type & 0xFFFF0000u)) {
    case 0x08000000:
    case 0x09000000:
        return type & 0xFFFF0000u;
    }
    if ((type & 0xFFE00000u) == 0x08200000u)
        return 0x08200000u;
    if ((type & SI_GC_WIRELESS) && !(type & 0x04000000u)) {
        if ((type & 0x8B100000u) == 0x8B100000u)
            return 0x8B100000u;
        if (!(type & SI_WIRELESS_CONT_MASK))
            return 0x88000000u;
    }
    if ((type & 0x09000000u) == 0x09000000u)
        return 0x09000000u;
    return SI_ERROR_UNKNOWN;
}
