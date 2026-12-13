// UNVERIFIED draft. func_80074F60 (0x80074F60..0x80075140; the inventory size of 3412 spans following routines).
#include "H_common.h"
extern "C" {

// Walks the 50 object slots of the environment's object array (stride 0x1BB0 from env+0x22AC) and, for slots in a
// "live" kind, asks func_80074E1C whether the slot touches any of several region records of the special-event object
// (selected by the stage counter at se+0x10000-0x6E28); on a hit calls func_80030E64(env, slot, 8, 0).
void func_80074F60(uint32_t se /* r3 */) {
    typedef int32_t (*Overlaps)(uint32_t se, uint32_t region, uint32_t slot_record);
    typedef void    (*Notify)(uint32_t env, uint32_t slot, uint32_t code, uint32_t arg);
    const Overlaps overlaps = reinterpret_cast<Overlaps>(0x80074E1Cu);
    const Notify   notify   = reinterpret_cast<Notify>(0x80030E64u);

    uint32_t slot_base = 0x22ACu;                       // r25 : offset of slot i inside the environment
    for (uint32_t i = 0; i != 0x32u; ++i, slot_base += 0x1BB0u) {
        const uint32_t env  = GLOB_ENV;
        const uint32_t slot = env + slot_base;           // r29
        const uint8_t  state = U8(slot + 0x1BA7u);
        if (static_cast<uint8_t>(state - 2u) <= 1u) continue;          // states 2 and 3 are skipped

        const int32_t kind = S8(slot + 0x1BA4u);                         // compared as a signed word
        // proceed for kind < 0, 2..4, 9, 12 and >= 14 ; skip 0,1,5..8,10,11,13
        bool consider;
        if (kind > 8)            consider = !(kind >= 10 && kind <= 11) && kind != 13;
        else if (kind >= 5)      consider = false;
        else                     consider = (kind > 1) || (kind < 0);
        if (!consider) continue;

        const uint32_t stage_addr = se + 0x10000u;
        const uint32_t stage  = U32(stage_addr - 0x6E28u);
        const uint32_t probe  = slot + 0x1B6Cu;                         // r31 : the slot's test record
        bool hit = false;
        if (stage - 0x37u <= 4u) {
            hit = overlaps(se, stage_addr - 0x6E24u, probe) != 0 ||
                  overlaps(se, stage_addr - 0x6DF4u, probe) != 0;
        }
        if (!hit && stage - 0x7Du <= 4u) {
            hit = overlaps(se, stage_addr - 0x6DC4u, probe) != 0 ||
                  overlaps(se, stage_addr - 0x6D94u, probe) != 0 ||
                  overlaps(se, stage_addr - 0x6D64u, probe) != 0;
        }
        if (!hit && stage - 0xC8u <= 4u) {
            hit = overlaps(se, stage_addr - 0x6D34u, probe) != 0 ||
                  overlaps(se, stage_addr - 0x6D04u, probe) != 0 ||
                  overlaps(se, stage_addr - 0x6CD4u, probe) != 0;
        }
        if (hit) notify(GLOB_ENV, i & 0xFFu, 8u, 0u);
    }
}
}
