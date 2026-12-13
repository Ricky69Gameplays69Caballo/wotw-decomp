// UNVERIFIED draft. asm_region_8000A544, asm_region_8000A858, asm_region_8006CF24.
#include "H_common.h"
extern "C" {

// 0x8000A544 (4 bytes): a lone `blr`.
void asm_region_8000A544(void) {}

// 0x8000A858 (4 bytes): a lone `blr`.
void asm_region_8000A858(void) {}

// 0x8006CF24 (20 bytes): this is not a function. It is the shared epilogue tail of the preceding
// routine (lwz r0,0x24(r1); mtlr r0; lmw r27,0xC(r1); addi r1,r1,0x20; blr), i.e. a function that
// saved r27..r31 in a 0x20-byte frame. No separate source exists; it is covered by that routine's return.
}
